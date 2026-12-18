
def xor(b1: bytes, b2: bytes):
    if(len(b1) != len(b2)):
        raise ValueError(f"Incompatible sizes for bitwise XOR: {len(b1)} and {len(b2)}")
    gen = (a ^ b for a,b in zip(b1, b2))   # iterating through b1/b2 produces int values
    return bytes(gen)

def _not(b: bytes):
    return bytes((   i ^ 0xFF for i in b   ))

def _or(b1: bytes, b2: bytes):
    if(len(b1) != len(b2)):
        raise ValueError(f"Incompatible sizes for bitwise OR: {len(b1)} and {len(b2)}")
    gen = (a | b for a,b in zip(b1,b2))
    return bytes(gen)
 
def _and(b1: bytes, b2: bytes):
    if(len(b1) != len(b2)):
        raise ValueError(f"Incompatible sizes for bitwise AND: {len(b1)} and {len(b2)}")
    gen = (a & b for a,b in zip(b1,b2))
    return bytes(gen)

def shift_r(b: bytes, num_bits: int):
    I = int.from_bytes(b, 'big')
    I >>= num_bits
    return I.to_bytes(len(b), 'big')

def shift_l(b: bytes, num_bits: int):
    I = int.from_bytes(b, 'big')
    I <<= num_bits
    _, I = divmod(I,  2 ** (8*len(b)) )
    return I.to_bytes(len(b), 'big')

def rot_r(b: bytes, num_bits: int):
    I = int.from_bytes(b, 'big')
    Q, R = divmod(I, 2**num_bits)
    
    shift_size = (len(b)*8 - num_bits)  # no. of bits to shift the lower part by
    if(shift_size < 0):
        raise RuntimeError(f"{shift_size}, {len(b)}, {b}")
    I = Q + R * (2**shift_size)
    return int(I).to_bytes(len(b), 'big')


def bits(b: bytes):
    def byte_to_bits(B):
        ret = []
        for i in range(8):
            ret.append(B % 2)
            B //= 2
        return reversed(ret)
    
    pieces = []
    for i in b:
        pieces.append(byte_to_bits(i))
    stringify = lambda piece: ''.join(('1' if i else '0' for i in piece))
    return ' '.join((stringify(p) for p in pieces))
    