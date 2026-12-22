import csv
import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from fabric.data import select
from fabric.splits import assign, build, catalog, digest


class Splits(unittest.TestCase):
    def test_counts(self):
        for n in (1768, 2045, 2353, 2422):
            pool = [dict(fabric="P1", image_id=str(i), source="normal.train") for i in range(n)]
            previous = {}
            for profile, divisor in (("full", 1), ("half", 2), ("quick", 5)):
                rows = list(assign(pool, profile, 101))
                active = {r["image_id"]: r["role"] for r in rows if r["role"] != "unused"}
                self.assertEqual(len(active), int(n / divisor + .5))
                self.assertEqual(list(active.values()).count("N_val"), round(len(active) / 5))
                if previous:
                    self.assertLess(active.items(), previous.items())
                previous = active

    def test_jobs(self):
        src = Path("examples/manifest.csv")
        with TemporaryDirectory() as d:
            out = Path(d)
            build(src, out)
            with (out / "jobs.csv").open() as f:
                jobs = list(csv.DictReader(f))
            self.assertEqual(len(jobs), 21)
            expected = [(p, g, g * 101, seed)
                        for p in ("full", "half", "quick")
                        for g in (1, 2, 3)
                        for seed in ((17,) if p == "quick" else (17, 29, 41))]
            self.assertEqual([(j["profile"], int(j["group"]), int(j["split_seed"]),
                               int(j["model_seed"])) for j in jobs], expected)
            groups = set()
            for job in jobs:
                path = out / job["mapping"]
                self.assertEqual(job["mapping_sha256"], digest(path))
                self.assertEqual(job["catalog_sha256"], digest(src))
                self.assertEqual(select(src, path, "P1", "N_eval")[0]["image_id"], "000026")
                self.assertEqual(select(src, path, "P1", "A_eval")[0]["image_id"], "000028")
                self.assertEqual(select(src, path, "P1", "excluded")[0]["image_id"], "000027")
                if job["profile"] == "quick":
                    self.assertEqual(job["model_seed"], "17")
                if job["profile"] == "full":
                    groups.add(tuple(r["image_id"] for r in select(src, path, "P1", "N_val")))
            self.assertEqual(len(groups), 3)

    def test_sources(self):
        with TemporaryDirectory() as d:
            root = Path(d)
            patterns = root / "ImageSets/Patterns"
            patterns.mkdir(parents=True)
            (root / "Images").mkdir()
            for i in range(1, 20):
                doc = {"normal": {"train": [str(i)]}}
                (patterns / f"pattern{i}.json").write_text(json.dumps(doc))
                (root / f"Images/{i}.jpg").write_bytes(bytes([i]))
            catalog(root, root / "catalog.csv")
            with (root / "catalog.csv").open() as f:
                self.assertEqual([r["fabric"] for r in csv.DictReader(f)], [f"P{i}" for i in range(1, 16)])
