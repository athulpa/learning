
from hashing import SHA256

Cacl_Hash_Value = SHA256().hash(b'')
Ref_Hash_Value  = bytes.fromhex("e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855")
print("Testing SHA256 for empty data:")
print("Reference: ", ' '.join((str(b) for b in Ref_Hash_Value)))
print("Calculated:", ' '.join((str(b) for b in Cacl_Hash_Value)))
print()