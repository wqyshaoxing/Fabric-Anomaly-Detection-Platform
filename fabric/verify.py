import csv
from collections import Counter
from pathlib import Path

import numpy as np

from .splits import DIVISORS, SEEDS, SPLITS, assign, digest

if not __debug__:
    raise RuntimeError("Run mapping checks without -O")


def read(path):
    with open(path, encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def verify(catalog, maps):
    catalog, maps = Path(catalog), Path(maps)
    rows = read(catalog)
    assert {r["fabric"] for r in rows} == {f"P{i}" for i in range(1, 16)}
    assert len({(r["fabric"], r["image_id"]) for r in rows}) == len(rows)
    assert len({r["image_sha256"] for r in rows}) == len(rows)
    jobs = read(maps / "jobs.csv")
    counts = read(maps / "counts.csv")
    assert len(counts) == 135 and len(jobs) == 21
    sha = digest(catalog)
    for profile in DIVISORS:
        for group, seed in enumerate(SPLITS, 1):
            path = maps / f"{profile}_{group}.csv"
            subset = [j for j in jobs if j["mapping"] == path.name]
            seeds = SEEDS[:1] if profile == "quick" else SEEDS
            assert sorted(int(j["model_seed"]) for j in subset) == list(seeds)
            fingerprint = digest(path)
            for j in subset:
                assert (j["profile"], int(j["group"]), int(j["split_seed"])) == (profile, group, seed)
                assert (j["catalog_sha256"], j["mapping_sha256"]) == (sha, fingerprint)
            actual = read(path)
            assert len(actual) == len(rows)
            for i in range(1, 16):
                fabric = f"P{i}"
                src = [r for r in rows if r["fabric"] == fabric]
                part = [r for r in actual if r["fabric"] == fabric]
                assert len(part) == len(src)
                assert {(r["image_id"], r["source"], r["role"], r["rank"]) for r in part} == {
                    (r["image_id"], r["source"], r["role"], str(r["rank"] or ""))
                    for r in assign(src, profile, seed)}
                assert all((r["profile"], int(r["group"]), int(r["split_seed"])) ==
                           (profile, group, seed) for r in part)
                row, = (r for r in counts if r["profile"] == profile and
                        int(r["group"]) == group and r["fabric"] == fabric)
                n = Counter(r["role"] for r in part)
                assert int(row["split_seed"]) == seed
                assert all(n[k] == int(row[k]) for k in ("N_fit", "N_val", "unused", "excluded", "N_eval", "A_eval"))
                for source, role in (("normal.test", "N_eval"), ("defect.test", "A_eval")):
                    ids = {r["image_id"] for r in src if r["source"] == source}
                    assert ids and ids == {r["image_id"] for r in part if r["role"] == role}


def check_masks(scores, masks, rows):
    assert scores.shape == masks.shape and len(rows) == len(scores)
    assert masks.dtype == bool
    assert all(r["role"] in ("N_eval", "A_eval") for r in rows)
    assert np.array_equal(masks.any(axis=(1, 2)), [r["role"] == "A_eval" for r in rows])


def check_reference(bank, reference):
    assert bank and reference
    assert all(r["role"] == "N_fit" for r in bank)
    assert all(r["role"] == "N_val" for r in reference)
    assert {r["image_sha256"] for r in bank}.isdisjoint(r["image_sha256"] for r in reference)
