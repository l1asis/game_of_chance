import struct

from random import randint, randrange, shuffle, choice, seed
from typing import Iterable

class Suit:
    DIAMONDS = 1, "♦"
    CLUBS =    2, "♣"
    HEARTS =   3, "♥"
    SPADES =   4, "♠"

class Rank:
    TWO =   2, "2"
    THREE = 3, "3"
    FOUR =  4, "4"
    FIVE =  5, "5"
    SIX =   6, "6"
    SEVEN = 7, "7"
    EIGHT = 8, "8"
    NINE =  9, "9"
    TEN =   10, "10"
    JACK =  11, "J"
    QUEEN = 12, "Q"
    KING =  13, "K"
    ACE =   14, "A"

SUITS = ("♦", "♣", "♥", "♠")
RANKS = ("2", "3", "4", "5", "6", "7", "8", "9", "10", "J", "Q", "K", "A")

INT_TO_SUIT = dict(zip(range(1, 5), SUITS))
SUIT_TO_INT = dict(zip(SUITS, range(1, 5)))

INT_TO_RANK = dict(zip(range(2, 15), RANKS))
RANK_TO_INT = dict(zip(RANKS, range(2, 15)))

class DurakCard(object):
    def __init__(self, suit, rank) -> None:
        self.suit = suit
        self.rank = rank

    @property
    def suit(self) -> tuple[int, str]:
        return self._suit
    @suit.setter
    def suit(self, value: int|str|tuple[int, str]) -> None:
        if isinstance(value, int):
            self._suit = (value, INT_TO_SUIT[value])
        elif isinstance(value, str):
            self._suit = (SUIT_TO_INT[value], value)
        elif isinstance(value, tuple[int, str]):
            self._suit = value

    @property
    def rank(self) -> tuple[int, str]:
        return self._rank
    @rank.setter
    def rank(self, value: int|str|tuple[int, str]) -> None:
        if isinstance(value, int):
            self._rank = (value, INT_TO_RANK[value])
        elif isinstance(value, str):
            self._rank = (RANK_TO_INT[value], value)
        elif isinstance(value, tuple[int, str]):
            self._rank = value
    
    @property
    def packed(self) -> bytes:
        return struct.pack(">B", self.suit[0]<<4 | self.rank[0])

    @property
    def ascii_parts(self) -> tuple[str, ...]:
        return (
            f"+{'-'*7}+",
            f"|{self.rank[1]:<2}{self.suit[1]:>5}|",
            f"|{' ':7}|",
            f"|{self.suit[1]:^7}|",
            f"|{' ':7}|",
            f"|{self.suit[1]:<5}{self.rank[1]:>2}|",
            f"+{'-'*7}+",
        )
    
    @property
    def ascii(self) -> str:
        return "\n".join(self.ascii_parts)

    @classmethod
    def choose_trump(cls, deck: list) -> tuple[list["DurakCard | DurakTrumpCard"], "DurakTrumpCard"]:
        """ Randomly find the trump card and insert it to the beginning of the deck.
            Returns the updated deck and the trump card. """
        seed()
        for _ in range(0, randint(2, 7)):
            shuffle(deck)
        trump_card = None
        while type(trump_card) != DurakTrumpCard:
            index = randrange(0, len(deck))
            trump_card = deck[index]
        deck.insert(0, deck.pop(index))
        return deck, trump_card

    @staticmethod
    def random_suit() -> str:
        seed(); suit = choice(SUITS)
        return suit

    @staticmethod
    def generate_deck(trump_suit: str = "", do_shuffle: bool = True):
        deck = [DurakCard(suit, rank) if suit != trump_suit else DurakTrumpCard(suit, rank) for rank in RANKS for suit in SUITS]
        if do_shuffle: seed(); shuffle(deck)
        return deck

    @staticmethod
    def to_bytes(iterable: Iterable["DurakCard | DurakTrumpCard"]) -> bytes:
        return b"".join(card.packed for card in iterable)

    @staticmethod
    def from_bytes(buffer: bytes, trump_suit: str = ""):
        assert len(buffer) <= 150, "Buffer is either too big or corrupted."
        unpacked = [(value >> 4, value & 0x0F) for value in struct.unpack(f">{len(buffer)}B", buffer)]
        cards = [DurakCard(suit, rank) if INT_TO_SUIT[suit] != trump_suit else DurakTrumpCard(suit, rank) for suit, rank in unpacked]
        return cards if len(cards) > 1 else cards[0]

    def __repr__(self) -> str:
        return f"DurakCard({self.suit[1]}, {self.rank[1]})"

    def __str__(self) -> str:
        return f"{self.suit[1]}{self.rank[1]}"
    
    def __eq__(self, card: object) -> bool:
        if self.suit[1] == card.suit[1] and self.rank[1] == card.rank[1]: return True
        return False

    def __lt__(self, card: object) -> bool:
        if self.suit[1] != card.suit[1] or self.rank[0] < card.rank[0]: return True
        return False

    def __gt__(self, card: object) -> bool:
        if self.suit[1] == card.suit[1] and self.rank[0] > card.rank[0]: return True
        return False

    def __le__(self, card: object) -> bool:
        if self.suit[1] != card.suit[1] or self.rank[0] <= card.rank[0]: return True
        return False

    def __ge__(self, card: object) -> bool:
        if self.suit[1] == card.suit[1] and self.rank[0] >= card.rank[0]: return True
        return False

class DurakTrumpCard(DurakCard):
    def __init__(self, suit, rank) -> None:
        super().__init__(suit, rank)

    def __repr__(self) -> str:
        return f"DurakTrumpCard({self.suit[1]}, {self.rank[1]})"

    def __lt__(self, card: object) -> bool:
        if type(card) is DurakTrumpCard and self.rank[0] < card.rank[0]: return True
        return False
    
    def __gt__(self, card: object) -> bool:
        if type(card) is DurakCard or (type(card) is DurakTrumpCard and self.rank[0] > card.rank[0]): return True
        return False

if __name__ == "__main__":
    import unittest

    class DurakCardsTest(unittest.TestCase):
        def test_generate_deck(self):
            deck = DurakCard.generate_deck()
            self.assertEqual(len(deck), 52)
            self.assertEqual(sum(type(card) is DurakCard for card in deck), 52)
        
        def test_generate_deck_trump(self):
            deck = DurakCard.generate_deck(Suit.CLUBS[1])
            self.assertEqual(len(deck), 52)
            self.assertEqual(sum(type(card) is DurakCard for card in deck), 39)
            self.assertEqual(sum(type(card) is DurakTrumpCard for card in deck), 13)

        def test_less_and_greater(self):
            for suit in SUITS:
                for rank in range(2, 14):
                    for second_rank in range(rank+1, 15):
                        for second_suit in SUITS:
                            self.assertLess(DurakCard(suit, INT_TO_RANK[rank]), DurakCard(second_suit, INT_TO_RANK[second_rank]))
                        self.assertGreater(DurakCard(suit, INT_TO_RANK[second_rank]), DurakCard(suit, INT_TO_RANK[rank]))

        def test_less_and_greater_trump(self):
            self.assertLess(DurakTrumpCard("♥", 3), DurakTrumpCard("♥", 14))
            self.assertGreater(DurakTrumpCard("♥", 14), DurakTrumpCard("♥", 3))
            for suit in ("♦", "♣", "♠"):
                for rank in RANKS:
                    self.assertGreater(DurakTrumpCard("♥", 2), DurakCard(suit, rank))
                    self.assertLess(DurakCard(suit, rank), DurakTrumpCard("♥", 2))
            for rank in RANKS[1:]:
                self.assertLess(DurakTrumpCard("♥", 2), DurakTrumpCard("♥", rank))
                self.assertGreater(DurakTrumpCard("♥", rank), DurakTrumpCard("♥", 2))

        def test_packed(self):
            self.assertEqual(DurakCard("♥", "2").packed, b"\x32")
            self.assertEqual(DurakCard("♠", "3").packed, b"\x43")
            self.assertEqual(DurakCard("♦", "4").packed, b"\x14")
            self.assertEqual(DurakCard("♣", "A").packed, b"\x2e")

        def test_to_from_bytes(self):
            deck = DurakCard.generate_deck()
            buffer = DurakCard.to_bytes(deck)
            recovered_deck = DurakCard.from_bytes(buffer)
            self.assertListEqual(deck, recovered_deck)

        def test_random_suit(self):
            for test_no in range(4):
                suit = DurakCard.random_suit()
                self.assertIn(suit, SUITS)

        def test_choose_trump(self):
            deck = DurakCard.generate_deck(DurakCard.random_suit(), True)
            deck, trump_card = DurakCard.choose_trump(deck)
            self.assertEqual(len(deck), 52)
            self.assertEqual(type(trump_card), DurakTrumpCard)
            self.assertEqual(deck.index(trump_card), 0)
    
    unittest.main(verbosity=2)