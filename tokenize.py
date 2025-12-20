from pathlib import Path

import pytoke as toke
import tqdm
import numpy as np

INPUT_PATH = Path('data/processed')
OUTPUT_PATH = Path('data/tokenized')
VOCAB = 'tokenizer.txt'

def tokenize(in_path: Path, out_path: Path, vocab_filename: str):
    out_path.mkdir(exist_ok=True)
    encoder = toke.Encoder()
    encoder.load_vocab(vocab_filename)

    print('counting + sorting filenames')
    filenames = tqdm.tqdm(sorted(list(in_path.glob('*.txt'))))

    counter = 0
    for txt_file in filenames:
        filenames.set_description(f'{txt_file}')
        with open(txt_file, 'r') as f:
            tokens: np.ndarray = encoder.encode(f.read())
        assert tokens.max() < 1024
        tokens.tofile(str(out_path / f'{counter:08}.bin'))
        counter += 1

def main():
    OUTPUT_PATH.mkdir(exist_ok=True)
    tokenize(INPUT_PATH / 'train', OUTPUT_PATH / 'train', 'tokenizer.txt')
    tokenize(INPUT_PATH / 'val', OUTPUT_PATH / 'val', 'tokenizer.txt')

if __name__ == '__main__':
    main()