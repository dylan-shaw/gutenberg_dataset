import os
import re
import random
from pathlib import Path

from tqdm import tqdm

INPUT_DIR = Path('txt-files')
TRAIN_DIR = Path('data/processed/train')
VAL_DIR = Path('data/processed/val')

TARGET_CHUNK_SIZE = 8 * 1024 # 8 KiB
RANDOM_SEED = 42

def strip_gutenberg(text: str) -> str:
    """
    Remove Project Gutenberg header and footer.
    """
    start_re = re.compile(
        r"\*\*\*\s*START OF (THIS|THE) PROJECT GUTENBERG EBOOK.*?\*\*\*",
        re.IGNORECASE | re.DOTALL,
    )
    end_re = re.compile(
        r"\*\*\*\s*END OF (THIS|THE) PROJECT GUTENBERG EBOOK.*?\*\*\*",
        re.IGNORECASE | re.DOTALL,
    )

    start_match = start_re.search(text)
    end_match = end_re.search(text)

    if start_match:
        text = text[start_match.end():]
    if end_match:
        text = text[:end_match.start()]

    return text.strip()


def chunk_text(text: str, target_size: int):
    """
    Chunk text into chunks, always ending on a blank line.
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

def main():
    TRAIN_DIR.mkdir(exist_ok=True, parents=True)
    VAL_DIR.mkdir(exist_ok=True, parents=True)
    random.seed(RANDOM_SEED)

    all_chunks = []

    filenames = tqdm(sorted(list(INPUT_DIR.rglob('*.txt'))))
    for filename in filenames:
        filenames.set_description(f'{filename}')
        with open(filename, "r", encoding="utf-8", errors="ignore") as f:
            raw_text = f.read()

        clean_text = strip_gutenberg(raw_text)
        chunks = chunk_text(clean_text, TARGET_CHUNK_SIZE)
        all_chunks.extend(chunks)

    random.shuffle(all_chunks)

    split_index = int(len(all_chunks) * 0.8)
    train_chunks = all_chunks[:split_index]
    val_chunks = all_chunks[split_index:]

    for i, chunk in enumerate(train_chunks):
        out_path = os.path.join(TRAIN_DIR, f"{i:08d}.txt")
        with open(out_path, "w", encoding="utf-8") as f:
            f.write(chunk)

    for i, chunk in enumerate(val_chunks):
        out_path = os.path.join(VAL_DIR, f"{i:08d}.txt")
        with open(out_path, "w", encoding="utf-8") as f:
            f.write(chunk)

    print(f"Done.")
    print(f"Training chunks: {len(train_chunks)}")
    print(f"Validation chunks: {len(val_chunks)}")

if __name__ == '__main__':
    main()