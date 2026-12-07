"""
Model deployment step.

Copies the trained model, its score and the ingestion record into the
production deployment folder. No new files are created; existing ones are
only copied.
"""
import json
import shutil
from pathlib import Path


################## Load config.json and correct path variable
PROJECT_ROOT = Path(__file__).resolve().parent

with open(PROJECT_ROOT / 'config.json', 'r') as f:
    config = json.load(f)

dataset_csv_path = PROJECT_ROOT / config['output_folder_path']
model_path = PROJECT_ROOT / config['output_model_path']
prod_deployment_path = PROJECT_ROOT / config['prod_deployment_path']

MODEL_NAME = 'trainedmodel.pkl'
SCORE_NAME = 'latestscore.txt'
RECORD_NAME = 'ingestedfiles.txt'


def deployment_sources() -> list[Path]:
    """
    List the files that make up a deployment.

    Returns
    -------
    list of Path
        Current locations, in this order, of:
        - trainedmodel.pkl in ``output_model_path``.
        - latestscore.txt in ``output_model_path``.
        - ingestedfiles.txt in ``output_folder_path``.
    """
    return [
        model_path / MODEL_NAME,
        model_path / SCORE_NAME,
        dataset_csv_path / RECORD_NAME,
    ]


def check_sources(sources: list[Path]) -> None:
    """
    Validate the deployment files before anything is copied.

    Checking up front means production is never left with a partial
    deployment. The score must also be at least as recent as the model, so
    the deployed ``latestscore.txt`` describes the model being deployed.

    Parameters
    ----------
    sources : list of Path
        Files to deploy, in the order returned by ``deployment_sources``
        (model first, then score, then ingestion record).

    Raises
    ------
    FileNotFoundError
        If any of the files does not exist.
    RuntimeError
        If latestscore.txt is older than trainedmodel.pkl.
    """
    missing = [str(p) for p in sources if not p.is_file()]
    if missing:
        raise FileNotFoundError(
            "Cannot deploy, missing file(s): " + ", ".join(missing))

    model_file, score_file = sources[0], sources[1]
    if score_file.stat().st_mtime < model_file.stat().st_mtime:
        raise RuntimeError(
            f"{score_file.name} is older than {model_file.name}; "
            "re-run scoring.py so the score matches the model being deployed.")


#################### Function for deployment
def store_model_into_pickle() -> list[Path]:
    """
    Copy the model, its score and the ingestion record to production.

    Copies trainedmodel.pkl, latestscore.txt and ingestedfiles.txt into
    ``prod_deployment_path`` (created if needed), keeping file timestamps.
    No new content is generated; existing files are only copied.

    Returns
    -------
    list of Path
        Paths of the copied files inside ``prod_deployment_path``.

    Raises
    ------
    FileNotFoundError
        If any of the three source files is missing.
    RuntimeError
        If latestscore.txt is older than trainedmodel.pkl.
    """
    sources = deployment_sources()
    check_sources(sources)

    prod_deployment_path.mkdir(parents=True, exist_ok=True)
    deployed = [Path(shutil.copy2(src, prod_deployment_path / src.name))
                for src in sources]
    return deployed


if __name__ == '__main__':
    for path in store_model_into_pickle():
        print(f"Deployed {path}")
