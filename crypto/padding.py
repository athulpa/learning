
from enum import StrEnum, auto

class PaddingSide(StrEnum):
    LEFT  = 'left'
    RIGHT = 'right'

ZERO_BYTE = b'\x00'
FULL_BYTE = b'\xff'

# put byte-0 on the left/right of the data to lengthen it to the target no. of bytes
def pad_till_target_size(data: bytes, final_num_bytes: int, side=PaddingSide.LEFT, pad_value=ZERO_BYTE):
    pad_value = bytes(pad_value[0:1])

    if(side == PaddingSide.LEFT):
        return pad_value * (final_num_bytes - len(data)) + data
    elif(side == PaddingSide.RIGHT):
        return data + pad_value * (final_num_bytes - len(data))

# put byte-0 on the left/right of one of the streams until both streams are of equal length
def pad_till_equal_size(b1: bytes, b2: bytes, side=PaddingSide.LEFT, pad_value=ZERO_BYTE):
    l1, l2 = len(b1), len(b2)
    if(l1 > l2):
        b2 = pad_till_target_size(data = b2, final_num_bytes = len(b1), side=side, pad_value=pad_value)
    elif(l1 < l2):
        b1 = pad_till_target_size(data = b1, final_num_bytes = len(b2), side=side, pad_value=pad_value)
    return b1, b2

