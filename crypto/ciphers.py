
from bitwise_ops import _not, _or, _and, xor, rot_r, shift_r

class BlockCipher:
    def __init__(self, block_length: int, key_length: int):
        self.block_length = block_length
        self.key_length = key_length

    def encrypt_block(self, key: bytes, data_block: bytes):
        raise NotImplementedError()

    def decrypt_block(self, key: bytes, data_block: bytes):
        raise NotImplementedError()


# ------------------------------ CUSTOM SHA-2 (SHACAL-2) PRIMITIVES ---------------------------------------
def add(*b, max_width_bytes):  # 'b' is a sequence where each item is a 'bytes'
    S = sum((  int.from_bytes(i, 'big') for i in b  ))
    S = S % (2**(8*max_width_bytes))
    return S.to_bytes(max_width_bytes, 'big')

# choose b/w the bits in 'y' or 'z' depending on the corresponding bit in 'x'
def choose(x: bytes, y: bytes, z: bytes):   # must be same length
    tmp1 = _and(x, y)
    tmp2 = _and(_not(x), z)
    return _or(tmp1, tmp2)

# for each bit, choose the value 0 or 1 that is in the majority among x,y,z at that position
def majority(x: bytes, y: bytes, z: bytes):
    tmp1 = _and(x,y)
    tmp2 = _and(y,z)
    tmp3 = _and(x,z)
    return xor(  xor(tmp1,tmp2),  tmp3  )
# -------------------------------------------------------------------------------------------------


class SHACAL_2(BlockCipher):  # with Davies-Meyer construction
    def __init__(self):
        super().__init__(block_length=32, key_length=64)

    def encrypt_block(self, key, data_block):
        if(len(key) != 64):
            raise ValueError(f"Expected length 64, got length {len(key)}")
        if(len(data_block) != 32):
            raise ValueError(f"Expected length 32, got length {len(data_block)}")
            
        H = [data_block[(4*i):(4*(i+1))] for i in range(8)]

        W = [key[(4*i):(4*(i+1))] for i in range(16)]

        for t in range(16,64):
            W.append(add(  self.sigma1(W[-2]), W[-7], self.sigma0(W[-15]), W[-16]  , max_width_bytes=4))

        a,b,c,d,e,f,g,h = H
        for t in range(64):
            a,b,c,d,e,f,g,h = self.compression_step(
                a, b, c, d, e, f, g, h,
                k = self.K[t],
                w = W[t]
            )

        return b''.join((a,b,c,d,e,f,g,h))
        # this following line incorporates the Davies-Meyer construction 
        #  ... viz. it does the feed-forward step which is a word-wise addition of the input data_block to the output)
        #return b''.join( [   add(H[i], v, max_width_bytes=4)   for i, v in enumerate((a,b,c,d,e,f,g,h))   ] )

    def decrypt_block(self, key, data_block):
        raise NotImplementedError()

    K = [
        bytes.fromhex(x) for x in [
            '428a2f98', '71374491', 'b5c0fbcf', 'e9b5dba5',
            '3956c25b', '59f111f1', '923f82a4', 'ab1c5ed5',
            'd807aa98', '12835b01', '243185be', '550c7dc3',
            '72be5d74', '80deb1fe', '9bdc06a7', 'c19bf174',
            'e49b69c1', 'efbe4786', '0fc19dc6', '240ca1cc',
            '2de92c6f', '4a7484aa', '5cb0a9dc', '76f988da',
            '983e5152', 'a831c66d', 'b00327c8', 'bf597fc7',
            'c6e00bf3', 'd5a79147', '06ca6351', '14292967',
            '27b70a85', '2e1b2138', '4d2c6dfc', '53380d13',
            '650a7354', '766a0abb', '81c2c92e', '92722c85',
            'a2bfe8a1', 'a81a664b', 'c24b8b70', 'c76c51a3',
            'd192e819', 'd6990624', 'f40e3585', '106aa070',
            '19a4c116', '1e376c08', '2748774c', '34b0bcb5',
            '391c0cb3', '4ed8aa4a', '5b9cca4f', '682e6ff3',
            '748f82ee', '78a5636f', '84c87814', '8cc70208',
            '90befffa', 'a4506ceb', 'bef9a3f7', 'c67178f2'
        ]
    ]

    @staticmethod
    def compression_step(a, b, c, d, e, f, g, h, /, k, w):

        T1 = add(  h, SHACAL_2.Sigma1(e), k, w, choose(x=e, y=f, z=g)  , max_width_bytes=4)

        T2 = add( SHACAL_2.Sigma0(a), majority(a,b,c)  , max_width_bytes=4)

        return (
                add(T1, T2, max_width_bytes=4),
                a,
                b,
                c,
                add(d, T1, max_width_bytes=4),
                e,
                f,
                g
            )


    @staticmethod
    def sigma0(word: bytes):
        tmp = xor(rot_r(word, 7),  rot_r(word, 18))
        return xor(tmp, shift_r(word, 3))

    @staticmethod
    def sigma1(word: bytes):
        tmp = xor(rot_r(word, 17),  rot_r(word, 19))
        return xor(tmp, shift_r(word, 10))

    @staticmethod
    def Sigma0(word: bytes):
        tmp = xor(rot_r(word, 2),  rot_r(word, 13))
        return xor(tmp, rot_r(word, 22))

    @staticmethod
    def Sigma1(word: bytes):
        tmp = xor(rot_r(word, 6),  rot_r(word, 11))
        return xor(tmp, rot_r(word, 25))
