
from bitwise_ops import xor
from ciphers import BlockCipher, SHACAL_2, add

class OneWayCompressionFn:
    def __init__(self, cipher: BlockCipher):
        self.cipher = cipher

    # Takes 2 inputs and returns 1 output, resulting in a data compression of some sort
    def compress(self, A, B):    
        raise NotImplementedError()


class DaviesMeyerConstruction(OneWayCompressionFn):
    def __init__(self, cipher: BlockCipher, feed_forward_fn = xor):
        super().__init__(cipher=cipher)
        self.feed_forward_fn = feed_forward_fn

    def compress(self, A, B):
        temp = self.cipher.encrypt_block(data_block = A, key = B)
        return self.feed_forward_fn(temp, A)

    # An alias to be called in some situations
    def merkle_damgard_step(self, prev_state, msg_block):
        return self.compress(A = prev_state, B = msg_block)


class Shacal2Compression(DaviesMeyerConstruction):
    def __init__(self):
        super().__init__(cipher=SHACAL_2(), feed_forward_fn=self.add_word_by_word)

    def merkle_damgard_step(self, prev_state, msg_block):
        if(len(prev_state) != 32):
            raise ValueError(f"Expected length 64, got length {len(prev_state)}")
        if(len(msg_block) != 64):
            raise ValueError(f"Expected length 64, got length {len(msg_block)}")
        
        return super().merkle_damgard_step(prev_state=prev_state, msg_block=msg_block)

    # feed-forward fn. used in the DM construction of SHA-2
    @staticmethod
    def add_word_by_word(a: bytes, b: bytes):  # adds 2 32-byte sequences, but treats each 4-byte word separately (no carry b/w words)
        return b''.join((   (add(a[i:(i+4)], b[i:(i+4)], max_width_bytes=4)   for i in range(0,32,4))   ))
