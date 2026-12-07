import argparse
import os
import sys

import mlflow
import hydra
from omegaconf import DictConfig


# --- Workaround: Hydra 1.3.x on Python 3.14 -----------------------------------
# Python 3.14's argparse validates help strings when an argument is added, and
# rejects Hydra's lazy (non-string) help for --shell-completion with
# "ValueError: badly formed help string". Convert such help objects to plain
# strings before the check. Remove once Hydra ships a 3.14-compatible release.
if sys.version_info >= (3, 14):
    _original_check_help = argparse.ArgumentParser._check_help

    def _check_help(self, action):
        if action.help is not None and not isinstance(action.help, str):
            action.help = str(action.help)
        _original_check_help(self, action)

    argparse.ArgumentParser._check_help = _check_help
# -------------------------------------------------------------------------------


def setup_wandb_api_key() -> None:
    """
    Make sure wandb can find the API key.

    wandb reads WANDB_API_KEY. If it is not set, copy it from WANB_API_KEY.
    Child processes started by mlflow.run inherit it, so every step is logged in.
    """
    if "WANDB_API_KEY" in os.environ:
        return
    if "WANB_API_KEY" not in os.environ:
        raise SystemExit(
            "No W&B API key found: set WANDB_API_KEY (or WANB_API_KEY) "
            "in your environment before running the pipeline."
        )
    os.environ["WANDB_API_KEY"] = os.environ["WANB_API_KEY"]


# This automatically reads in the configuration
@hydra.main(config_path='.', config_name='config', version_base='1.3')
def go(config: DictConfig):

    setup_wandb_api_key()

    # Setup the wandb experiment. All runs will be grouped under this name
    os.environ["WANDB_PROJECT"] = config["main"]["project_name"]
    os.environ["WANDB_RUN_GROUP"] = config["main"]["experiment_name"]

    # You can get the path at the root of the MLflow project with this:
    root_path = hydra.utils.get_original_cwd()

    _ = mlflow.run(
        os.path.join(root_path, "download_data"),
        "main",
        env_manager="local",  # use the current (Poetry) env; the step runs via "poetry run"
        parameters={
            "file_url": config["data"]["file_url"],
            "artifact_name": "iris.csv",
            "artifact_type": "raw_data",
            "artifact_description": "Input data"
        },
    )

    _ = mlflow.run(
        os.path.join(root_path, "process_data"),
        "main",
        env_manager="local",  # use the current (Poetry) env; the step runs via "poetry run"
        parameters={
            "input_artifact": "iris.csv:latest",
            "artifact_name": "clean_data.csv",
            "artifact_type": "processed_data",
            "artifact_description": "Cleaned data"
        },
    )


if __name__ == "__main__":
    go()