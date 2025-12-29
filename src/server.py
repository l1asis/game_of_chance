import asyncio
import logging
import secrets

from cards import DurakCard, DurakTrumpCard
from packet import Packet
from constants import MessageType, PlayerRole, END_OF_PACKET

CLIENTS_TYPE = dict[bytes, tuple[asyncio.StreamReader, asyncio.StreamWriter]]
NICKNAMES_TYPE = dict[bytes, str] # CLIENT_ID --> USERNAME
HANDS_TYPE = dict[bytes, list[DurakCard|DurakTrumpCard]]
LOGGING_FORMAT = u"%(asctime)-28s %(filename)-20s %(levelname)s: %(message)s"
GAME_STAGES = ["LOBBY", "GAME", "END"]

logger = logging.getLogger(__name__)
logging.basicConfig(filename='goc_server.log', level=logging.DEBUG, format=LOGGING_FORMAT, filemode="w", encoding="utf-8")

clients: CLIENTS_TYPE = {}
nicknames: NICKNAMES_TYPE = {}

game_stage = "LOBBY"
players_max = 2
players_actual = 0
player_hands: HANDS_TYPE = {}
deck = None
trump_card = None
thrower = None
defender = None
skipper = None
table = []
bounce = []

def cycle(iterable, index: int = 0):
    if iterable and 0 <= index < len(iterable):
        while True:
            yield iterable[index]
            index = (index+1) % len(iterable)

async def tell_cards_count_and_nicknames() -> None:
    """ Separator: b'~ ~' (b' ' is 32 in decimal, 0x20 in hex and surrounded by b'~')"""
    logging.info(f"Telling the players the cards count & nicknames of all players (and index)")
    counter, cc_and_nicknames_data = 0, b"~ ~".join([len(player_hands[client_id]).to_bytes(length=1, byteorder="big") \
                                             + nickname.encode("utf-8") for client_id, nickname in nicknames.items()])
    logging.debug(f"Encoded Cards Count & Nicknames: {cc_and_nicknames_data!r}")
    for client_id, (reader, writer) in clients.items():
        data = counter.to_bytes(length=1, byteorder="big") + cc_and_nicknames_data
        await send(writer, Packet(MessageType.SERVER_TELL_NICKNAMES, data).packed)
        counter += 1

async def tell_roles(thrower: bytes, defender: bytes) -> None:
    data = b""
    for client_id in clients.keys():
        if client_id == thrower: data += PlayerRole.THROWER.to_bytes(byteorder="big")
        elif client_id == defender: data += PlayerRole.DEFENDER.to_bytes(byteorder="big")
        else: data += PlayerRole.SKIPPER.to_bytes(byteorder="big")
    await broadcast(Packet(MessageType.SERVER_TELL_ROLES, data).packed)

async def next_client_id(client_id: bytes) -> bytes:
    """ Gives the next 'player' after given client_id in the clients list.
        Needed when deciding who will be thrower/defender """
    ids = list(clients.keys())
    return ids[(ids.index(client_id)+1) % len(ids)]

async def next_roles(defender: bytes, has_defended: bool = True) -> tuple[bytes, bytes]:
    if has_defended:
        return defender, await next_client_id(defender)
    return (new_thrower := await next_client_id(defender)), await next_client_id(new_thrower)

async def deal_cards_from_the_deck() -> None:
    ...

async def give_initial_hands_and_roles() -> None:
    global player_hands, thrower, defender
    smallest_trump = None
    for client_id, (reader, writer) in clients.items():
        player_hands[client_id] = []
        for pass_no in range(6):
            player_hands[client_id].append((card := deck.pop(-1)))
            logging.debug(f"Assigning card {card} to {writer.get_extra_info('peername')}")
            if type(card) == DurakTrumpCard and (not smallest_trump or card < smallest_trump):
                logging.debug(f"Found the smallest trump (player {nicknames[client_id]}): {card!r} instead of {smallest_trump!r}")
                thrower, smallest_trump = client_id, card
        packet = Packet(MessageType.SERVER_GIVE_GENERATED_HAND, DurakCard.to_bytes(player_hands[client_id]))
        await send(writer, packet.packed)
    if not thrower: thrower = next(iter(clients.keys()))
    defender = await next_client_id(thrower)
    logging.info(f"Decided that {nicknames[thrower]!r} is a thrower, and {nicknames[defender]!r} is a defender.")
    logging.debug(f"IDS of these players: {thrower=!r}, {defender=!r}")
    await tell_cards_count_and_nicknames()
    await tell_roles(thrower, defender)

# SERVER COROUTINES
async def send(writer: asyncio.StreamWriter, data: bytes) -> None:
    logging.info(f"Send: {len(data)} bytes to {writer.get_extra_info('peername')}")
    writer.write(data)
    await writer.drain()

async def broadcast(data: bytes) -> None:
    for reader, writer in clients.values():
        await send(writer, data)

async def close_connection(writer: asyncio.StreamWriter):
    logging.info(f"Closing the connection with {writer.get_extra_info('peername')}")
    if not writer.is_closing():
        writer.close()
        await writer.wait_closed()

async def close_all_connections():
    for reader, writer in clients.values():
        await close_connection(writer)

async def handle_connection(reader: asyncio.StreamReader, writer: asyncio.StreamWriter):
    global game_stage, players_actual, player_hands, deck, trump_card, thrower, defender, skipper

    logging.info(f"Client {(client_address := writer.get_extra_info('peername'))} was connected")
    if players_actual >= players_max or game_stage != "LOBBY":
        await close_connection(writer); return
    clients[(client_id := secrets.token_bytes(nbytes=32))] = (reader, writer)
    players_actual += 1
    await broadcast(Packet(MessageType.SERVER_GIVE_CLIENTS_COUNT, players_actual.to_bytes(byteorder="big")).packed)

    packet = None
    while True:
        data = await reader.readuntil(separator=END_OF_PACKET)
        logging.info(f"Recevived {len(data)} bytes from {client_address}")
        logging.debug(f"Bytes: {data!r}")
        packet = Packet.from_bytes(data)
        if packet.msg_type == MessageType.CLIENT_CLOSE:
            break
        elif packet.msg_type == MessageType.CLIENT_GIVE_NICKNAME:
            nickname = packet.data.decode("utf-8")
            nicknames[client_id] = nickname
            if " " in nickname:
                send(MessageType.SERVER_CLOSE, b"")
                logging.info(f"Bad nickname from {client_address}. Should not contain whitespaces.")
                break
            logging.info(f"Registered nickname {nickname!r} from {client_address}")
        else:
            logging.debug(f"{game_stage=} {players_actual=} {players_max=}")
            if game_stage == "LOBBY" and players_actual == players_max:
                logging.info("Preparing the game...")
                game_stage = "GAME"
                deck, trump_card = DurakCard.choose_trump(DurakCard.generate_deck(DurakCard.random_suit()))
                logging.info(f"Generated the deck with {len(deck)} cards. Trump Card: {trump_card}")
                logging.debug(f"Deck: {repr(deck)}")
                logging.info(f"Telling the players the trump card.")
                await broadcast(Packet(MessageType.SERVER_TELL_TRUMP_CARD, trump_card.packed).packed)
                await give_initial_hands_and_roles()
                ...
                # TODO: Send a packet with messagetype "START_GAME" ???
                
                

    del clients[client_id]
    del nicknames[client_id]
    players_actual -= 1
    await close_connection(writer)

async def main(host, port):
    server = await asyncio.start_server(handle_connection, host, port)

    addrs = ', '.join(str(sock.getsockname()) for sock in server.sockets)
    logging.info(f'Server is serving on {addrs}')

    async with server:
        await server.serve_forever()

if __name__ == "__main__":
    asyncio.run(main("127.0.0.1", 8080))
