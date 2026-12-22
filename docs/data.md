# 数据与实验规模 · Data and evaluation profiles

## 使用方案草案 · Proposed use

待讨论。本页不变更任何已冻结的划分。把来源、评价人群和计算规模作为三个独立字段记录。

Draft for discussion. Existing splits remain frozen. Track source, evaluation population and compute profile separately.

| 数据来源 · Source | 拟回答的问题 · Research question | 评价人群 · Population |
|---|---|---|
| ZJU-Leaper | 同一方法在不同织物上是否稳定？ Does one method work across fabrics? | 主评价候选为 P1–P15 各类官方完整测试。逐类核查原始清单、掩码语义和可评价性后才能标完整。Candidate primary evaluation uses each official test split after checking manifests, masks and eligibility. |
| YIFID-1 | 性质是否能在另一数据来源复现？ Do findings replicate on another source? | 另表报告。先核对版本、类别、角色和掩码，SL 与 CL/SP 分列。Evaluate separately after checking release, categories, split and masks. Separate SL from CL/SP. |

同一数据源内可以建立辅助视图。HIGH 衡量人工筛选样本上的行为。面积分层衡量细小区域覆盖。全测试像素与瑕疵图内像素分别回答整体定位和图内定位。每种视图保留原图 ID 及母集标识，记录排除数量与理由。重叠视图不相加。复用已经看过的测试集不能称为新盲测。

Use auxiliary views within each source. HIGH studies curated examples. Size bins study small regions. Pooled pixels and within-defect-image pixels answer different localization questions. Keep parent IDs, exclusions and reasons. Do not add overlapping counts or claim prior test sets as fresh blind tests.

## 历史示例 · Historical examples

以下数量仅属于特定清单，不定义今后抽样规模或数据集总量。These counts describe past manifests only.

| 历史视图 · Past view | 正常图 / 瑕疵图 · Normal / defective | 复用限制 · Reuse limit |
|---|---|---|
| P1 HIGH | 905 / 232 | 人工筛选瑕疵。Curated positives. |
| P14 官方测试 · Official test | 1274 / 418 | 核对原图 ID 与掩码。Match source IDs and masks. |
| P15 官方测试 · Official test | 1178 / 353 | 另列对应版本。Record the release separately. |
| YIFID-1 SL1/8/9/10/11/13/16 | 依清单 · Manifest specific | 自定义 seed 43，历史距离精度偏差未验收。Custom seed 43 with unresolved historical precision discrepancies. |

## 清单接口 · Manifest interface

按授权从发布方取得原图，在本地生成 [CSV](../examples/manifest.csv)。模板路径为虚构示例。每个数据版本单独一份，保存相对路径、原图 ID、角色、各规模成员标记。另存原图及掩码 SHA256、采集组、划分种子、清单哈希与预处理参数。按原图及采集组分割后再裁切。

Obtain licensed data from its publisher. The CSV uses illustrative paths. Use one manifest per dataset release with relative paths, original IDs, roles and membership flags. Record image and mask SHA256, acquisition groups, split seed, manifest hash and transforms. Split by source and group before cropping.

```python
from fabric.data import select, load

rows = select("examples/manifest.csv", "P14", "N_fit", "quick")
image, mask = load("data", rows[0])  # Requires local files / 需要本地数据
```

select(manifest, fabric, role, profile) 按 CSV 原序返回字典列表。load(root, row) 返回 H×W×3 uint8 RGB 与 H×W bool。mask 空路径为正常，单通道非零为瑕疵。须预先对齐，标签重采样使用最近邻。

select returns row dictionaries in file order. load returns uint8 RGB and a Boolean mask. Blank mask paths denote normal images. Supply aligned grayscale masks with nonzero defects. Resize masks with nearest-neighbor interpolation.

## 计算规模草案 · Proposed compute profiles

以下为可修改的首版模板。函数仅读取冻结标记，不随机重抽，不改历史协议。

These are editable planning defaults. Selection reads frozen flags without resampling or changing past protocols.

| profile | 正常拟合与开发 · Normal fit and development | 评价 · Evaluation |
|---|---|---|
| quick 快速探索 | P1、P14、P15 各取约 20% 正常拟合与开发图，种子 17。About 20% of normal fit and development images per pilot class, seed 17. | 只看正常侧诊断，不能估计真实逃逸率。Normal diagnostics only. Real escape rate is unavailable. |
| large 大样本验证 | P1、P14、P15 正常拟合与开发池全用，种子 17。Full fit and development pools for the pilot classes, seed 17. | 方法冻结后逐类完整测试，不用来调参。Full pilot tests after method freeze, without tuning. |
| full 全量验证 | 所有声明类别与可用正常池，17/29/41 按协议分别拟合。All declared classes, separate approved seeds. | 全部冻结正常与瑕疵测试，逐类逐种子。All frozen tests per class and seed. |

在每个角色及类别内用固定排序和固定种子保存嵌套成员。记录原图、网格、采样池、校准和测试的实际数量。全图拟合池仍可能限定 65536 个网格。只减少预测头样本和缩减码本拟合池是不同实验。

Freeze nested selections per role and fabric using stable ordering and a fixed seed. Record actual counts for images, grids, sampled features, calibration and tests. Full image coverage may still use a 65,536-grid reservoir. Reducing head training and reducing codebook training are distinct interventions.

N_fit 拟合原型，N_val 决定正常容量与参数，cal0 可估计评分权重，cal1 可独立校准，N_eval 与 A_eval 仅作冻结测试。历史若复用 N_val 校准须标明。模型比较共享 ID。不得用测试选参数。

N_fit fits prototypes. N_val selects capacity on normals. cal0 can estimate weights and cal1 can calibrate independently. N_eval and A_eval are frozen tests. Disclose validation reuse. Match IDs across models. Never tune on the test set.

## 逃逸率的样本角色 · Populations for escape rate

正常阈值由独立正常校准图给出。N_eval 估计跨图误报，A_eval 标注内统计逃逸，标注外另报背景误报。若用正常测试图最大值作描述性参照，须另标为事后统计。所有方法同一图像、同一标注范围，各自用同一校准清单计算本方法阈值。没有独立校准集时披露复用情况。

Use held-out normal calibration images for thresholds. N_eval measures false alarms, annotated A_eval positions measure escape and unmarked positions measure background false alarms. Label test-derived maxima as retrospective. Share image IDs, masks and calibration membership across methods while computing method-specific thresholds. Disclose reused calibration sets.
