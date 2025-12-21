"""
This module filters out books based on how well they are suited for training a foundation model.
There is some bias here. For this dataset, the preference is English text, modern as possible.
"""

from pathlib import Path
import re

import pandas as pd

def author_year_ok(author: str) -> bool:
    if pd.isna(author):
        # means the author probably wasn't one person.
        # there might be documents that don't have significant
        # meaning or good language in them in that case
        return False

    if 'BCE' in author:
        # probably not english, or translated into english that
        # is far from being modern
        return False

    # Extract all 4-digit numbers
    years = re.findall(r'\d{4}', author)

    if not years:
        # if there aren't years, we don't know for sure that there
        # was an author who wrote the text
        return False

    # we don't want super old text, it has to be at least within
    # the last century or two
    max_year = max(int(y) for y in years)
    return max_year >= 1940

def locc_ok(locc):
    if pd.isna(locc):
        return False

    # split on ';' and strip whitespace
    codes = [c.strip() for c in locc.split(';')]

    # reject multiple classifications
    if len(codes) != 1:
        return False

    # whitelist
    return codes[0] in {'PR', 'PS', 'PN', 'PZ'}

def main(catalog_path: Path = Path('data/pg_catalog.csv')):

    catalog = pd.read_csv(catalog_path)

    original_length = len(catalog)

    # filter them!
    catalog = catalog[catalog['Type'] == 'Text']
    catalog = catalog[catalog['Language'] == 'en']
    catalog = catalog[catalog["Authors"].apply(author_year_ok)]
    catalog = catalog[catalog["LoCC"].apply(locc_ok)]

    final_length = len(catalog)

    catalog.to_csv('data/filtered_catalog.csv')

    print('done.')
    print(f'  original # of books is {original_length}')
    print(f'  final # of books is {final_length}')

if __name__ == '__main__':
    main()