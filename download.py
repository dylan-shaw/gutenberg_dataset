from pathlib import Path

from tqdm import tqdm
import requests
import zipfile
import tarfile

URL = 'https://www.gutenberg.org/cache/epub/feeds/txt-files.tar.zip'
ZIP_PATH = Path('data/txt-files.tar.zip')
TAR_PATH = Path('data/txt-files.tar')
EXTRACT_DIR = Path('data/txt-files')

def download():
    if ZIP_PATH.exists():
        return

    response = requests.get(URL, stream=True)

    total_size = int(response.headers.get('content-length', 0))
    block_size = 1024

    with tqdm(total=total_size, unit='B', unit_scale=True) as progress_bar:
        with open(ZIP_PATH, 'wb') as file:
            for data in response.iter_content(block_size):
                progress_bar.update(len(data))
                file.write(data)

    if total_size != 0 and progress_bar.n != total_size:
        raise RuntimeError("Could not download file")

def extract():
    if EXTRACT_DIR.exists():
        return

    if not TAR_PATH.exists():
        with zipfile.ZipFile(ZIP_PATH, 'r') as zip_ref:
            zip_ref.extractall()

    EXTRACT_DIR.mkdir(exist_ok=True)

    with tarfile.open(TAR_PATH, 'r') as tar_ref:
        tar_ref.extractall(EXTRACT_DIR)

def main():
    Path('data').mkdir(exist_ok=True)
    download()
    extract()

if __name__ == '__main__':
    main()