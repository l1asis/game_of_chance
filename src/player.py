import secrets
import hashlib

class Player(object):
    def __init__(self, username: str) -> None:
        self.username = username
        # self.hand = [] I think i want it to be in a separate class for cards!!!! Inheritance and all the stuff
        self.__salt = secrets.token_bytes(nbytes=6)
        self.__hash = hashlib.sha256(self.__salt + self.username.encode("utf-8")).digest()
    
    @property
    def username(self):
        return self.__username
    @username.setter
    def username(self, new_username: str):
        assert 0 < len(new_username) <= 26, f"Username length should be less-or-equal 26 symbols."
        self.__username = new_username

    @property
    def salt(self):
        return self.__salt
    
    @property
    def hash(self):
        return self.__hash

    def __str__(self) -> str:
        return f"Player('{self.username}')"

    def __hash__(self) -> int:
        return int.from_bytes(self.__hash, "big")

if __name__ == "__main__":
    p = Player("itsme!")
    print(p, p.salt, p.hash, hash(p))