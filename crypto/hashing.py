
from padding import pad_till_target_size, PaddingSide, ZERO_BYTE
from one_way_compression import Shacal2Compression

from enum import Enum

SHA256_IV = bytes.fromhex(
    "6a09e667bb67ae853c6ef372a54ff53a510e527f9b05688c1f83d9ab5be0cd19"
)
    
class CryptographicHashFunction:
    def hash(self, data: bytes):
        pass

class MerkleDamgardConstruction(CryptographicHashFunction):
    def __init__(self, state_length: int, data_block_length: int, IV: bytes, compression_fn):
        self.IV = IV
        self.state_length = state_length
        self.data_block_length = data_block_length
        self.compression_fn = compression_fn

    def hash(self, data: bytes):
        internal_state = self.IV
        for data_block in self.group_into_blocks(data, block_size=self.data_block_length):
            internal_state = self.compression_fn.merkle_damgard_step(prev_state = internal_state, msg_block = data_block)
        
        return self.finalisation_fn(internal_state)

    @staticmethod
    def group_into_blocks(data: bytes, block_size: int):
        for i in range(0, len(data), block_size):
            if(i + block_size <= len(data)):
                yield data[i:(i+block_size)]
            else:
                yield pad_till_target_size(data[i:], block_size, side=PaddingSide.RIGHT, pad_value=ZERO_BYTE)

    @staticmethod
    def finalisation_fn(internal_state: bytes):
        return internal_state


class InputReadingState(Enum):
    FRESH = 0
    PARTIAL = 1
    COMPLETE = 2


class SHA256(MerkleDamgardConstruction):
    def __init__(self):
        super().__init__(
                            state_length = 32,
                            data_block_length = 64,
                            IV = SHA256_IV,
                            compression_fn = Shacal2Compression(),
        )

    @staticmethod
    def group_into_blocks(data: bytes, block_size: int = 64):
        i = 0
        while(i+64 <= len(data)):   # yield complete blocks
            yield data[i:(i+64)]
            i += 64

        rem_data = data[i:]
        rem_data += b'\x80'

        data_length_bits_suffix = (8*len(data)).to_bytes(8, 'big')
        if(len(rem_data) <= 56):
            yield pad_till_target_size(rem_data, 56, side=PaddingSide.RIGHT, pad_value=ZERO_BYTE) + data_length_bits_suffix
        else:
            yield pad_till_target_size(rem_data, 64, side=PaddingSide.RIGHT, pad_value=ZERO_BYTE)
            yield pad_till_target_size(data_length_bits_suffix, 64,  side=PaddingSide.LEFT, pad_value=ZERO_BYTE)


# Use this to process large data
# Call reset() to start, then process arbitrarily-sized chunks using next_chunk(), and finally call no_more_chunks() to get the hash value
class SHA256_Chunked():
    def __init__(self):
        self.reset()
        self.compression_fn = Shacal2Compression()

    def reset(self):
        self.rem_bytes = b''
        self.total_length_bits = 0
        self.internal_state = SHA256_IV
        self.input_state = InputReadingState.FRESH
        
    def next_chunk(self, data: bytes):
        self.rem_bytes += data
        self.input_state = InputReadingState.PARTIAL
        
        i = 0
        while(i+64 <= len(self.rem_bytes)):   # get complete blocks
            self._update_hash_state(data_block = self.rem_bytes[i:(i+64)])
            self.total_length_bits += 512  # block length in bits = 64 * 8
            i += 64    
        
        self.rem_bytes = self.rem_bytes[i:]
        # always leaves self.rem_bytes with length < 64


    def no_more_chunks(self):
        self.total_length_bits += 8*len(self.rem_bytes)
        length_suffix_8_Bytes = self.total_length_bits.to_bytes(8, 'big')

        self.rem_bytes += b'\x80'
        
        if(len(self.rem_bytes) <= 56):
            final_block = pad_till_target_size(self.rem_bytes, 56, side=PaddingSide.RIGHT, pad_value=ZERO_BYTE) + length_suffix_8_Bytes
            self._update_hash_state(final_block)
        else:
            penultimate_block = pad_till_target_size(self.rem_bytes, 64, side=PaddingSide.RIGHT, pad_value=ZERO_BYTE)
            final_block = pad_till_target_size(length_suffix_8_Bytes, 64,  side=PaddingSide.LEFT, pad_value=ZERO_BYTE)
            
            self._update_hash_state(penultimate_block)
            self._update_hash_state(final_block)

        self.input_state = InputReadingState.COMPLETE
        return self.internal_state
        
    # process a complete block - must have length 64 bytes
    def _update_hash_state(self, data_block: bytes):
        if(len(data_block) != 64):
            raise ValueError(f"Expected size 64 bytes, got {len(data_block)}")
        self.internal_state = self.compression_fn.merkle_damgard_step(prev_state = self.internal_state, msg_block = data_block)
