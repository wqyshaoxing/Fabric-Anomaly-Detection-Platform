import csv
from pathlib import Path

import numpy as np
from PIL import Image


def select(manifest, fabric, role, profile):
    with open(manifest, encoding="utf-8-sig") as f:
        return [r for r in csv.DictReader(f) if r["fabric"] == fabric
                and r["role"] == role and r[profile] == "1"]


def load(root, row):
    image = Image.open(Path(root) / row["image"]).convert("RGB")
    mask = np.zeros((image.height, image.width), bool)
    if row["mask"]:
        mask = np.asarray(Image.open(Path(root) / row["mask"]).convert("L")) > 0
    return np.asarray(image), mask
