import csv
from pathlib import Path

import numpy as np
from PIL import Image


def select(catalog, mapping, fabric, role):
    with open(mapping, encoding="utf-8-sig") as f:
        ids = {r["image_id"]: r for r in csv.DictReader(f)
               if r["fabric"] == fabric and r["role"] == role}
    with open(catalog, encoding="utf-8-sig") as f:
        return [r | ids[r["image_id"]] for r in csv.DictReader(f)
                if r["fabric"] == fabric and r["image_id"] in ids]


def load(root, row):
    image = Image.open(Path(root) / row["image"]).convert("RGB")
    mask = np.zeros((image.height, image.width), bool)
    if row["mask"]:
        mask = np.asarray(Image.open(Path(root) / row["mask"]).convert("L")) > 0
    return np.asarray(image), mask
