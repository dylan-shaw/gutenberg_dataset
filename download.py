from pathlib import Path

from tqdm import tqdm
import requests
import zipfile
import tarfile

TXT_URL = 'https://www.gutenberg.org/cache/epub/feeds/txt-files.tar.zip'
TXT_ZIP_PATH = Path('data/txt-files.tar.zip')
TXT_TAR_PATH = Path('data/txt-files.tar')

CATALOG_URL = 'https://www.gutenberg.org/cache/epub/feeds/pg_catalog.csv'
CATALOG_PATH = Path('data/pg_catalog.csv')

def download_txt():
    if TXT_ZIP_PATH.exists():
        return

    response = requests.get(TXT_URL, stream=True)

    total_size = int(response.headers.get('content-length', 0))
    block_size = 1024

    with tqdm(total=total_size, unit='B', unit_scale=True) as progress_bar:
        with open(TXT_ZIP_PATH, 'wb') as file:
            for data in response.iter_content(block_size):
                progress_bar.update(len(data))
                file.write(data)

    if total_size != 0 and progress_bar.n != total_size:
        raise RuntimeError("Could not download file")

def extract_txt():
    if TXT_TAR_PATH.exists():
        return

    if not TXT_TAR_PATH.exists():
        with zipfile.ZipFile(TXT_ZIP_PATH, 'r') as zip_ref:
            zip_ref.extractall()

def download_catalog():
    if CATALOG_PATH.exists():
        return
    response = requests.get(CATALOG_URL)
    if response.status_code != 200:
        raise RuntimeError(f'failed to download catalog, error code: {response.status_code}')
    with open(CATALOG_PATH, 'wb') as f:
        f.write(response.content)

def main():
    Path('data').mkdir(exist_ok=True)
    download_txt()
    extract_txt()
    download_catalog()

if __name__ == '__main__':
    main()