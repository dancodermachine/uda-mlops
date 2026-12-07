"""
Data ingestion step.

Finds every CSV file in the configured input folder, stacks them into a
single de-duplicated DataFrame, writes it to ``finaldata.csv`` and keeps a
record of the source file names in ``ingestedfiles.txt``.
"""
import json
from pathlib import Path

import pandas as pd


############# Load config.json and get input and output paths
PROJECT_ROOT = Path(__file__).resolve().parent

with open(PROJECT_ROOT / 'config.json', 'r') as f:
    config = json.load(f)

input_folder_path = PROJECT_ROOT / config['input_folder_path']
output_folder_path = PROJECT_ROOT / config['output_folder_path']

DATASET_NAME = 'finaldata.csv'
RECORD_NAME = 'ingestedfiles.txt'


def find_csv_files(folder: Path) -> list[Path]:
    """
    List the CSV files contained in a folder.

    Only regular files whose extension is ``.csv`` (case-insensitive) are
    returned; sub-folders are ignored. File names are never hard-coded, so
    the result adapts to however many files the folder holds.

    Parameters
    ----------
    folder : Path
        Directory to scan (e.g., ``input_folder_path``).

    Returns
    -------
    list of Path
        Paths of the CSV files, sorted by name so the ingestion order is
        stable between runs.
    """
    return sorted(p for p in folder.iterdir()
                  if p.is_file() and p.suffix.lower() == '.csv')


############# Function for data ingestion
def merge_multiple_dataframe() -> tuple[pd.DataFrame, list[str]]:
    """
    Combine all input CSV files into one de-duplicated dataset.

    Reads every CSV found in ``input_folder_path``, stacks them into a single
    DataFrame and removes duplicate rows. The result is written to
    ``output_folder_path/finaldata.csv`` and the names of the files read are
    saved to ``output_folder_path/ingestedfiles.txt`` as a Python list
    literal, so later steps can tell which data has already been ingested.

    Returns
    -------
    tuple of (pd.DataFrame, list of str)
        - The merged dataset containing only unique rows.
        - The file names (not full paths) of every CSV that was read.

    Raises
    ------
    FileNotFoundError
        If ``input_folder_path`` contains no CSV files.
    """
    csv_files = find_csv_files(input_folder_path)
    if not csv_files:
        raise FileNotFoundError(f"No CSV files found in {input_folder_path}")

    frames = [pd.read_csv(path) for path in csv_files]
    merged = (pd.concat(frames, ignore_index=True)
                .drop_duplicates()
                .reset_index(drop=True))

    output_folder_path.mkdir(parents=True, exist_ok=True)
    merged.to_csv(output_folder_path / DATASET_NAME, index=False)

    # Record of the ingested files, stored as a Python list literal
    ingested_names = [path.name for path in csv_files]
    with open(output_folder_path / RECORD_NAME, 'w') as record:
        record.write(repr(ingested_names))

    return merged, ingested_names


if __name__ == '__main__':
    data, files = merge_multiple_dataframe()
    print(f"Ingested {len(files)} file(s) -> {len(data)} unique rows "
          f"saved to {output_folder_path / DATASET_NAME}")
