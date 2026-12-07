"""
Model reporting step.

Scores the deployed model on the test data and saves a confusion matrix
plot as ``confusionmatrix.png`` in ``output_model_path``.
"""
import json
from pathlib import Path

import matplotlib
matplotlib.use('Agg')  # render to file only; no display needed
import matplotlib.pyplot as plt
import pandas as pd
from sklearn.metrics import ConfusionMatrixDisplay

from diagnostics import model_predictions
from training import TARGET


############### Load config.json and get path variables
PROJECT_ROOT = Path(__file__).resolve().parent

with open(PROJECT_ROOT / 'config.json', 'r') as f:
    config = json.load(f)

dataset_csv_path = PROJECT_ROOT / config['output_folder_path']
test_data_path = PROJECT_ROOT / config['test_data_path']
model_path = PROJECT_ROOT / config['output_model_path']

TEST_FILE = 'testdata.csv'
PLOT_NAME = 'confusionmatrix.png'
CLASS_NAMES = ['stayed (0)', 'exited (1)']


############## Function for reporting
def score_model(output_path: Path | str | None = None) -> Path:
    """
    Plot the deployed model's confusion matrix on the test data.

    Reads ``test_data_path/testdata.csv``, obtains predictions from the
    deployed model through ``diagnostics.model_predictions`` and compares
    them with the actual ``exited`` values. The plot is saved as a PNG.

    Parameters
    ----------
    output_path : Path or str, optional
        File to save the plot to. Defaults to
        ``output_model_path/confusionmatrix.png``.

    Returns
    -------
    Path
        Location of the saved confusion matrix image.

    Raises
    ------
    FileNotFoundError
        If the test data or the deployed model cannot be found.
    """
    output_path = Path(output_path or model_path / PLOT_NAME)

    test_df = pd.read_csv(test_data_path / TEST_FILE)
    actual = test_df[TARGET].tolist()
    predicted = model_predictions(test_df)

    fig, ax = plt.subplots(figsize=(5, 4.5))
    ConfusionMatrixDisplay.from_predictions(
        actual, predicted, labels=[0, 1], display_labels=CLASS_NAMES,
        cmap='Blues', colorbar=False, ax=ax)
    ax.set_title(f'Deployed model on {TEST_FILE} (n={len(actual)})')
    fig.tight_layout()

    output_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(output_path, dpi=150)
    plt.close(fig)

    return output_path


if __name__ == '__main__':
    print(f"Confusion matrix saved to {score_model()}")
