import struct
from constants import MSG_HEADER, END_OF_PACKET

class Packet:
    def __init__(self, msg_type: int, data: bytes) -> None:
        self.msg_type = msg_type
        self.data = data
    
    @property
    def packed(self) -> bytes:
        assert 0 <= self.msg_type <= 255, "Incorrect message type. (should be between 0 and (2**8 - 1))"
        assert 0 <= len(self.data) <= 416, "Incorrect data length. (should be less than or equal to 416 bytes)"
        return struct.pack(f">6s B {len(self.data)}s 6s", MSG_HEADER, self.msg_type, self.data, END_OF_PACKET)
    
    @classmethod
    def from_bytes(self, buffer: bytes):
        assert 7 <= len(buffer) <= 429, "Incorrect buffer length."
        header, msg_type = struct.unpack_from(">6s B", buffer)
        assert header == MSG_HEADER, "Malformed header."
        data, end = struct.unpack_from(f">{len(buffer)-13}s 6s", buffer, offset=7)
        assert end == END_OF_PACKET, "Malformed end of packet."
        return Packet(msg_type, data)