# Agent execution contract / 智能体执行协议

Scope = evaluation platform. No implicit training, remote execution, test-driven selection or publication. 仅执行用户授权的阶段。This contract supersedes the example profile flags in v0.1.0.

## 1. Resolve inputs / 解析输入

- Dataset = ZJU-Leaper, official ImageSets/Patterns/pattern{1..15}.json only. Class keys P1…P15. Exclude P16–P19. Never substitute a curated subset. 不合并其他数据源。
- Bind run_id, source commit, package versions, dataset root, manifest paths, target class list, encoder/weights hashes, preprocessing, grid geometry, bank policy, score direction, calibration source, postprocessing and output directory. 不继承旧实验划分。
- Keep raw data read-only. Use an immutable catalog plus mapping files. Reuse matching hashes. If absent, generate once under a fresh run. 禁止覆盖或按模型重抽。
- Install via `python -m pip install -e .`. Verify with `python -m unittest discover -s tests`. Smoke test `from examples.demo import demo; overall, bins = demo()`. Synthetic output is not data evidence.

## 2. Resolve job / 固化任务

```python
import csv
from pathlib import Path
from fabric.splits import catalog, build, digest
from fabric.data import select, load
from fabric.verify import verify, check_masks, check_reference

# Once per version / 仅初建
catalog(root, run / "catalog.csv")
build(run / "catalog.csv", run / "maps")
```

- root, run are existing Path objects. Read maps/jobs.csv with csv.DictReader. Use the composite key (profile, group, model_seed). Split seed = 101/202/303 for groups 1/2/3. Model seeds = 17/29/41 per group for full and half, 17 for quick. One-group quick uses group 1 unless specified. Never choose the strongest group. 不择优选组。
- Verify digest(catalog_path) and digest(mapping_path) against job.catalog_sha256 and job.mapping_sha256. Join on (fabric, image_id) as strings, preserving leading zeros. Verify per-class role counts against maps/counts.csv, uniqueness, disjoint source images and identical held-out ID sets across all nine maps. 校验失败中止并记录。
- For each job iterate fabrics separately. 21 job rows × 15 fabrics = 315 class-model conditions for one method across all profiles. Run only requested profiles. Do not pool split repeats as independent tests.

```python
verify(run / "catalog.csv", run / "maps")  # Once per immutable set, without -O
# profile: str, group/model_seed: int, fabric: "P1" ... "P15"
with (run / "maps/jobs.csv").open() as f:
    job, = (j for j in csv.DictReader(f) if
            (j["profile"], int(j["group"]), int(j["model_seed"])) == (profile, group, model_seed))
catalog_path = run / "catalog.csv"
mapping_path = run / "maps" / job["mapping"]
assert digest(catalog_path) == job["catalog_sha256"]
assert digest(mapping_path) == job["mapping_sha256"]
roles = {k: select(catalog_path, mapping_path, fabric, k)
         for k in ("N_fit", "N_val", "N_eval", "A_eval")}
image, mask = load(root, roles["N_fit"][0])
```

## 3. Fit → freeze → evaluate / 拟合、冻结、评价

- Seed model RNGs with model_seed. Fit solely on N_fit. Use N_val for normal validation. Declare N_val reuse if it calibrates thresholds. No third split is prescribed. Never fit on unused, excluded or test rows. Freeze fit state, scoring and calibration before test access. 模型训练由调用项目实现。
- Inputs = RGB uint8 [H,W,3], Boolean GT [H,W]. Preserve source geometry. Nearest-neighbor GT resampling only. Align test predictions in N_eval + A_eval row order by ID. Confirm nonempty masks on A_eval and empty masks on N_eval. Missing/inconsistent data → report partial coverage, do not relabel.
- Provide finite high-is-anomalous maps [N,H,W] at the same pixel resolution for calibration and evaluation. If specified, apply fabric.analysis.score_map once per native grid. Record sigma and interpolation. Never rescale each test image independently.

```python
from fabric.metrics import calibrate, evaluate
from fabric.size import by_size
from fabric.analysis import escape, tails, quantiles

check_masks(test_maps, masks, roles["N_eval"] + roles["A_eval"])
thresholds = calibrate(val_maps, q=.99)
overall = evaluate(test_maps, masks, thresholds)
regions = by_size(test_maps, masks, thresholds)
```

- Report image and pooled pixel AUROC/AP, FPR at recall .90/.95, TPR at FPR .001/.01/.05, achieved budgets, AUPRO .30/.05, five fixed-threshold rates. Score > threshold is positive. Eight-connected GT areas in pixels: [1,100], [101,400], [401,800], [801,∞). Distinguish region bins from largest-component image bins.
- Diagnostics: for this protocol bind bank_source=N_fit, reference_source=N_val. Run check_reference(roles["N_fit"], roles["N_val"]) on the actual source rows, store role hashes and thresholds. No N_eval reference. Use escape(normal_distances, defect_distances) on native nearest distances from the same bank and metric. Strict < for escape, ≤ for miss. Report ties. Declare grid-to-GT projection. Never infer reassignment from unpaired observations. Analyze normal test, defect background and defect foreground separately. 分开原生距离与最终像素分数。
- Inference: align source IDs, pair models, resample images or larger acquisition clusters, recompute nonlinear metrics, declare multiplicity family. Never treat pixels, groups or model seeds as independent test images. See docs/statistics.md.

## 4. Persist / 持久化

Output key = (run_id, method, fabric, profile, group, split_seed, model_seed, scope). Store job, hashes, thresholds, counts, metrics, region bins, timings, missing-value reasons and status. Keep full per-condition results including regressions. No test-based tuning. Report computation and independent acceptance separately. 禁止将真实图像、私有路径、模型、逐图映射或运行产物提交 Git。

References: [data](docs/data.md) · [metrics](docs/detection.md) · [diagnostics](docs/analysis.md) · [escape](docs/escape.md) · [registry](docs/METRIC_REGISTRY.json)
