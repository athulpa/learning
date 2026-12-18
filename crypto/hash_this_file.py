#!/usr/bin/python

from hashing import SHA256_Chunked

import os
import sys
from tqdm import tqdm

CHUNK_SIZE = 4096  # in bytes
PRGOGRESS_THRESHOLD = 100 * (2**10)  # in bytes

if(len(sys.argv) > 1):
    filename = sys.argv[1]
else:
    filename = input().strip()

if not os.path.isfile(filename):
    print(f"File not found: '{filename}'")
    exit()

SS = SHA256_Chunked()
SS.reset()

pbar = tqdm(unit="Bytes", unit_scale=True)

with open(filename, 'rb') as infile:
    while(chunk := infile.read(CHUNK_SIZE)):
        SS.next_chunk(chunk)

        pbar.update(CHUNK_SIZE)

hash_value = SS.no_more_chunks()
print(hash_value.hex())