"""
ViT fine-tuning on Food121 with MLflow tracking.
"""

import io

import mlflow
import mlflow.transformers
import numpy as np
import pyarrow.parquet as pq
import torch
import yaml
from datasets import load_dataset_builder
from huggingface_hub import HfFileSystem
from mlflow.tracking import MlflowClient
from PIL import Image as PILImage
from torch.optim import Adam
from torch.utils.data import DataLoader, Dataset
from transformers import AutoImageProcessor, AutoModelForImageClassification


def load_params():
    with open("params.yaml") as f:
        return yaml.safe_load(f)


class FoodDataset(Dataset):
    def __init__(self, examples, feature_extractor):
        self.examples = examples
        self.feature_extractor = feature_extractor

    def __len__(self):
        return len(self.examples)

    def __getitem__(self, idx):
        ex = self.examples[idx]
        inputs = self.feature_extractor(
            images=ex["image"].convert("RGB"), return_tensors="pt"
        )
        return {
            "pixel_values": inputs["pixel_values"].squeeze(0),
            "labels": torch.tensor(ex["label"], dtype=torch.long),
        }


def load_resized(image_bytes, size):
    image = PILImage.open(io.BytesIO(image_bytes))
    image.draft("RGB", size)  # JPEG: decode at reduced resolution (less RAM)
    return image.convert("RGB").resize(size)


def load_data(params):
    """
    Load a random sample of num_samples images without downloading the dataset.

    The full dataset is 1.6 GB (plus a ~1.5 GB converted copy on disk), and
    streaming it with a shuffle buffer needs ~3 GB of RAM. Instead, pick the
    random rows first, then read only the Parquet row groups (~100 images each)
    that contain them, straight from the Hub, one group at a time.
    """
    cfg = params["dataset"]
    num_labels = load_dataset_builder(cfg["name"]).info.features["label"].num_classes

    fs = HfFileSystem()
    files = sorted(fs.glob(f"datasets/{cfg['name']}/**/{cfg['split']}-*.parquet"))
    parquets = [pq.ParquetFile(fs.open(f)) for f in files]

    # Address of every row: (file, row group, row inside the group)
    rows = [
        (fi, gi, ri)
        for fi, pf in enumerate(parquets)
        for gi in range(pf.metadata.num_row_groups)
        for ri in range(pf.metadata.row_group(gi).num_rows)
    ]
    rng = np.random.default_rng(cfg["seed"])
    picked = rng.choice(len(rows), size=cfg["num_samples"], replace=False)

    wanted = {}  # (file, row group) -> [(row inside group, position in sample)]
    for pos, idx in enumerate(picked):
        fi, gi, ri = rows[idx]
        wanted.setdefault((fi, gi), []).append((ri, pos))

    feature_extractor = AutoImageProcessor.from_pretrained(params["model"]["name"])
    size = (feature_extractor.size["width"], feature_extractor.size["height"])

    examples = [None] * cfg["num_samples"]
    for (fi, gi), targets in wanted.items():
        group = parquets[fi].read_row_group(gi, columns=["image", "label"])
        images, labels = group.column("image"), group.column("label")
        for ri, pos in targets:
            # Decode one photo and shrink it to the model's input size (224x224)
            # right away, so 500 images take tens of MB of RAM.
            examples[pos] = {
                "image": load_resized(images[ri].as_py()["bytes"], size),
                "label": labels[ri].as_py(),
            }
        del group, images, labels

    split = int(len(examples) * (1 - cfg["val_split"]))
    train_ds = FoodDataset(examples[:split], feature_extractor)
    val_ds = FoodDataset(examples[split:], feature_extractor)
    return train_ds, val_ds, num_labels, feature_extractor


def train_epoch(model, loader, optimizer, device):
    model.train()
    total_loss, steps = 0.0, 0
    for batch in loader:
        pixel_values = batch["pixel_values"].to(device)
        labels = batch["labels"].to(device)
        optimizer.zero_grad()
        loss = model(pixel_values=pixel_values, labels=labels).loss
        loss.backward()
        optimizer.step()
        total_loss += loss.item()
        steps += 1
    return total_loss / steps


def evaluate(model, loader, device):
    model.eval()
    correct, total = 0, 0
    with torch.no_grad():
        for batch in loader:
            pixel_values = batch["pixel_values"].to(device)
            labels = batch["labels"].to(device)
            preds = model(pixel_values=pixel_values).logits.argmax(dim=-1)
            correct += (preds == labels).sum().item()
            total += len(labels)
    return correct / total if total > 0 else 0.0


def main():
    params = load_params()
    tr = params["training"]
    mf = params["mlflow"]
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"Device: {device}")

    print(
        f"Loading {params['dataset']['num_samples']} samples from {params['dataset']['name']}..."
    )
    train_ds, val_ds, num_labels, feature_extractor = load_data(params)
    train_loader = DataLoader(train_ds, batch_size=tr["batch_size"], shuffle=True)
    val_loader = DataLoader(val_ds, batch_size=tr["batch_size"])
    print(
        f"Train: {len(train_ds)} samples  Val: {len(val_ds)} samples  Classes: {num_labels}"
    )

    print("Loading ViT model...")
    model = AutoModelForImageClassification.from_pretrained(
        params["model"]["name"],
        num_labels=num_labels,
        ignore_mismatched_sizes=True,
    ).to(device)

    # Freeze backbone
    # only train the classification head for speed
    for name, param in model.named_parameters():
        if "classifier" not in name:
            param.requires_grad = False

    optimizer = Adam(
        filter(lambda p: p.requires_grad, model.parameters()), lr=tr["learning_rate"]
    )

    mlflow.set_tracking_uri(mf["tracking_uri"])
    mlflow.set_experiment(mf["experiment_name"])

    with mlflow.start_run() as run:
        mlflow.log_params(
            {
                "model": params["model"]["name"],
                "num_labels": num_labels,
                "num_samples": params["dataset"]["num_samples"],
                "learning_rate": tr["learning_rate"],
                "num_epochs": tr["num_epochs"],
                "frozen_backbone": True,
            }
        )
        for key, value in mf["tags"].items():
            mlflow.set_tag(key, value)

        print("Training classification head...")
        for epoch in range(tr["num_epochs"]):
            loss = train_epoch(model, train_loader, optimizer, device)
            acc = evaluate(model, val_loader, device)
            mlflow.log_metric("train_loss", loss, step=epoch)
            mlflow.log_metric("val_accuracy", acc, step=epoch)
            print(
                f"Epoch {epoch + 1}/{tr['num_epochs']}  loss={loss:.4f}  val_acc={acc:.4f}"
            )

        print("Logging and registering model...")
        mlflow.transformers.log_model(
            transformers_model={
                "model": model.to("cpu"),
                "image_processor": feature_extractor,
            },
            artifact_path=mf["model_artifact_name"],
            task="image-classification",
        )
        model_name = params["registry"]["model_name"]
        model_uri = f"runs:/{run.info.run_id}/{mf['model_artifact_name']}"
        mv = mlflow.register_model(model_uri, model_name)

        client = MlflowClient()
        client.set_registered_model_alias(model_name, "dev", mv.version)
        print(f"Registered as version {mv.version} with alias 'dev'.")

        print(f"Run complete. run_id={run.info.run_id}")
        return run.info.run_id


if __name__ == "__main__":
    main()
