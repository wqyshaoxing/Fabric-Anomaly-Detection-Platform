import csv
import hashlib
import json
from collections import Counter
from itertools import groupby
from pathlib import Path

SPLITS = (101, 202, 303)
SEEDS = (17, 29, 41)
DIVISORS = {"full": 1, "half": 2, "quick": 5}
ROLES = {"normal.test": "N_eval", "defect.test": "A_eval", "defect.train": "excluded"}


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write(path, rows):
    with path.open("x", encoding="utf8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def catalog(root, output):
    root = Path(root)
    records = []
    for i in range(1, 16):
        src = root / f"ImageSets/Patterns/pattern{i}.json"
        sha = digest(src)
        for label, sets in json.loads(src.read_text()).items():
            for split, ids in sets.items():
                for x in sorted(ids):
                    image = f"Images/{x}.jpg"
                    mask = f"Annotations/masks/{x}.png" if label == "defect" else ""
                    records.append(dict(fabric=f"P{i}", image_id=x, source=f"{label}.{split}",
                                        image=image, mask=mask, image_sha256=digest(root / image),
                                        mask_sha256=digest(root / mask) if mask else "", split_sha256=sha))
    write(Path(output), records)


def assign(rows, profile, seed):
    def order(r):
        key = f"{seed}/{r['fabric']}/{r['image_id']}"
        return hashlib.sha256(key.encode()).digest()

    pool = sorted((r for r in rows if r["source"] == "normal.train"), key=order)
    rank = {r["image_id"]: i for i, r in enumerate(pool, 1)}
    divisor = DIVISORS[profile]
    limit = (len(pool) + divisor // 2) // divisor
    for row in rows:
        i = rank.get(row["image_id"])
        if i is None:
            role = ROLES[row["source"]]
        elif i > limit:
            role = "unused"
        else:
            role = "N_val" if i % 5 == 3 else "N_fit"
        yield dict(fabric=row["fabric"], image_id=row["image_id"], source=row["source"],
                   rank=i, role=role, profile=profile, split_seed=seed)


def build(catalog, output):
    catalog, output = Path(catalog), Path(output)
    output.mkdir(parents=True, exist_ok=True)
    with catalog.open(encoding="utf-8-sig") as f:
        rows = sorted(csv.DictReader(f), key=lambda r: (int(r["fabric"][1:]), r["image_id"]))
    groups = [list(g) for k, g in groupby(rows, lambda r: r["fabric"]) if 1 <= int(k[1:]) <= 15]
    counts, jobs = [], []
    source_hash = digest(catalog)
    for profile in DIVISORS:
        for group, seed in enumerate(SPLITS, 1):
            path = output / f"{profile}_{group}.csv"
            mapping = []
            for fabric in groups:
                part = list(assign(fabric, profile, seed))
                mapping.extend(r | dict(group=group) for r in part)
                n = Counter(r["role"] for r in part)
                counts.append(dict(profile=profile, group=group, split_seed=seed,
                                   fabric=fabric[0]["fabric"], N_fit=n["N_fit"], N_val=n["N_val"], unused=n["unused"],
                                   excluded=n["excluded"], N_eval=n["N_eval"], A_eval=n["A_eval"]))
            write(path, mapping)
            sha = digest(path)
            for model in (SEEDS[:1] if profile == "quick" else SEEDS):
                jobs.append(dict(profile=profile, group=group, split_seed=seed, model_seed=model,
                                 mapping=path.name, mapping_sha256=sha, catalog_sha256=source_hash))
    write(output / "counts.csv", counts)
    write(output / "jobs.csv", jobs)
