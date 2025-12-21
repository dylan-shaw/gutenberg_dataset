import io
import re
import random
from pathlib import Path
from tarfile import TarFile, TarInfo

import pandas as pd
import numpy as np
from tqdm import tqdm

def strip_gutenberg(text: str) -> str | None:
    """
    each gutenberg text book has a header and a footer.
    they aren't regular, but they more or less follow the same
    format. as a de-duplication technique, this function removes
    the header and footer from the book text.
    """
    start_re = re.compile(
        r"\*\*\*\s*START OF (THIS|THE) PROJECT GUTENBERG.*?\*\*\*",
        re.IGNORECASE | re.DOTALL,
    )
    end_re = re.compile(
        r"\*\*\*\s*END OF (THIS|THE) PROJECT GUTENBERG.*?\*\*\*",
        re.IGNORECASE | re.DOTALL,
    )

    start_match = start_re.search(text)
    if start_match:
        text = text[start_match.end():]
    else:
        # if this fails, I am too suspicious to let
        # the text pass
        return None

    end_match = end_re.search(text)
    if end_match:
        text = text[:end_match.start()]
    else:
        # if we can't find the end marker, this must
        # be something weird. let's be safe
        return None

    return text.strip()


def chunk_text(text: str, target_size: int) -> list[str]:
    """
    split text into chunks, always ending on a blank line.
    this way, each chunk is more or less a complete set of
    coherent sentences.  each chunk ends up begin a sample
    in the datasets.
    """
    paragraphs = re.split(r"\n\s*\n", text)
    chunks = []
    current = []

    current_size = 0

    for para in paragraphs:
        para = para.strip()
        if not para:
            continue

        para_with_spacing = para + "\n\n"
        para_size = len(para_with_spacing.encode("utf-8"))

        if current_size + para_size > target_size and current:
            chunks.append("".join(current).rstrip() + "\n")
            current = []
            current_size = 0

        current.append(para_with_spacing)
        current_size += para_size

    if current:
        chunks.append("".join(current).rstrip() + "\n")

    return chunks

def get_book_numbers(catalog_path: Path) -> list[int]:
    """
    gets the book numbers from the filtered gutenberg
    catalog. not that these numbers are 1-based indices,
    so the first element has an index of 1.
    """
    import pandas as pd
    catalog = pd.read_csv(catalog_path)
    rows = catalog['Text#'].tolist()
    return [int(row) for row in rows]

def chunk_tar(tarfile: TarFile, book_numbers: list[int], chunk_size: int, min_book_size: int) -> tuple[list[str], int]:
    """
    splits the tar file into chunks
    """
    all_chunks = []
    total_size = 0
    books = tqdm(book_numbers)
    for number in books:
        filename = f'cache/epub/{number}/pg{number}.txt'
        books.set_description(f'reading {filename}')
        try:
            book = tarfile.extractfile(filename)
        except KeyError as e:
            continue
        assert book is not None
        book_text = strip_gutenberg(book.read().decode('utf-8'))
        if book_text is None:
            continue
        if len(book_text) < min_book_size:
            continue
        chunks = chunk_text(book_text, target_size=chunk_size)
        all_chunks += chunks
        total_size += len(book_text)
    return all_chunks, total_size

def create_dataset(tarfile: TarFile,
                   book_numbers: list[int],
                   output_file: Path):
    chunks, total_size = chunk_tar(tarfile, book_numbers, chunk_size=8192, min_book_size=8192)
    outfile = TarFile(output_file, 'w')
    counter = 0
    chunks_ = tqdm(chunks)
    for chunk in chunks_:
        filename = f'gutenberg_train_{counter:08}.txt'
        chunks_.set_description(f'writing {filename}')
        info = TarInfo(name=filename)
        utf8_chunk = chunk.encode('utf-8')
        info.size = len(utf8_chunk)
        outfile.addfile(info, fileobj=io.BytesIO(utf8_chunk))
        counter += 1

    print(f'{output_file}:')
    print(f'  total books: {len(book_numbers)}')
    print(f'  total usable data: {total_size} [characters]')

def process(tar_path: Path, catalog_path: Path, seed: int):
    rng = random.Random(seed)
    book_numbers = get_book_numbers(catalog_path)
    rng.shuffle(book_numbers)
    tarfile = TarFile(tar_path, 'r')
    split_index = int(len(book_numbers) * 0.99)
    train_books = sorted(book_numbers[:split_index])
    val_books = sorted(book_numbers[split_index:])
    create_dataset(tarfile, train_books, Path('gutenberg_train.tar'))
    create_dataset(tarfile, val_books, Path('gutenberg_val.tar'))

def main():
    process(tar_path=Path('data/txt-files.tar'),
            catalog_path=Path('data/filtered_catalog.csv'),
            seed=0)

if __name__ == '__main__':
    main()