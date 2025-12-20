"""
This module is just for checking the tokenized data, to make sure it decodes right.
"""

import pytoke as toke
import numpy as np

def test_file(index: int):
    tokens = np.fromfile(f'data/tokenized/train/{index:08}.bin', dtype=np.uint16)
    decoder = toke.Decoder()
    decoder.load_vocab('tokenizer.txt')
    text = decoder.decode(tokens)
    print(text)

test_file(index=0)