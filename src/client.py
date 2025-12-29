import socket
import threading
import time

from constants import END_OF_PACKET
from constants import MessageType
from packet import Packet
from queue import Queue
from cards import DurakCard

class Client(object):
    def __init__(self, host: str, port: int) -> None:
        self.client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        if self.client.connect_ex((host, port)):
            raise Exception(f"Couldn't connect to {(host, port)}. The server is unreachable.")
        self.queue = Queue()
        self.flag_close = False
        self.receive_thread = threading.Thread(target=self.receive)
        self.receive_thread.start()

    def receive(self):
        while True:
            try:
                if self.flag_close: break
                buffer = self.client.recv(1024)
                if buffer:
                    while buffer:
                        data, sep, buffer = buffer.partition(END_OF_PACKET)
                        packet = Packet.from_bytes(data + sep)
                        if packet.msg_type == MessageType.SERVER_CLOSE:
                            self.flag_close = True
                            self.client.close()
                            break
                        self.queue.put(packet)
            except:
                self.client.close()
                break
    
    def send(self, msg_type: int, data: bytes = b""):
        try:
            packet = Packet(msg_type, data)
            self.client.sendall(packet.packed)
            if msg_type == MessageType.CLIENT_CLOSE:
                self.flag_close = True
                self.client.close()
        except:
            self.client.close()

    def get_last_packet(self) -> Packet|None:
        if not self.queue.empty():
            return self.queue.get(block=False)
        return None
    
if __name__ == "__main__":
    from constants import MessageType

    nickname = input("Enter nickname: ").encode("utf-8")

    client = Client("127.0.0.1", 8080)
    client.send(MessageType.CLIENT_GIVE_NICKNAME, nickname)
    client.send(MessageType.CLIENT_READY)
    while True:
        print(f"Queue: {(packet := client.get_last_packet())}")
        if packet:
            print(f"{packet.msg_type=} {packet.data=}")
            if packet.msg_type == MessageType.SERVER_TELL_TRUMP_CARD:
                trump_suit = DurakCard.from_bytes(packet.data).suit[1]
            elif packet.msg_type == MessageType.SERVER_GIVE_GENERATED_HAND:
                print(f"Hand: {DurakCard.from_bytes(packet.data, trump_suit)}") # TODO: server should send the trump card
        time.sleep(3)