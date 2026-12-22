# 数据与实验规模 · Data and evaluation profiles

## 数据目录 · Dataset catalog

| 数据 · Dataset | 使用范围 · Scope | 可比性边界 · Limits |
|---|---|---|
| ZJU-Leaper | P1–P15 逐类报告。Report each fabric separately. | 记录官方版本与掩码规则。Record official release and mask policy. |
| P1 HIGH | 人工选出的 232 张瑕疵图与 905 张正常测试图。232 selected defective and 905 normal images. | 单列此子集。Keep this subset separate from the official population. |
| P14 / P15 | 已用清单的正常与瑕疵测试数分别为 1274/418、1178/353。Reference test counts are normal/defective. | 数量相同不能代替 ID 核对。Match IDs as well as counts. |
| YIFID-1 | SL1/8/9/10/11/13/16，历史自定义 seed 43 角色与源掩码。Custom seed 43 split and source masks. | CL/SP 单列。历史距离精度问题尚未验收。Separate CL/SP. Historical distance precision discrepancies remain unresolved. |

按授权从发布方取得原图，在本地生成 [CSV](../examples/manifest.csv)。模板路径为虚构示例。每个数据版本单独一份，保存相对路径、原图 ID、角色、各规模成员标记。另存原图及掩码 SHA256、采集组、划分种子、清单哈希与预处理参数。按原图及采集组分割后再裁切。

Obtain licensed data from its publisher. The CSV uses illustrative paths. Use one manifest per dataset release with relative paths, original IDs, roles and membership flags. Record image and mask SHA256, acquisition groups, split seed, manifest hash and transforms. Split by source and group before cropping.

```python
from fabric.data import select, load

rows = select("examples/manifest.csv", "P14", "N_fit", "quick")
image, mask = load("data", rows[0])  # Requires local files / 需要本地数据
```

select(manifest, fabric, role, profile) 按 CSV 原序返回字典列表。load(root, row) 返回 H×W×3 uint8 RGB 与 H×W bool。mask 空路径为正常，单通道非零为瑕疵。须预先对齐，标签重采样使用最近邻。

select returns row dictionaries in file order. load returns uint8 RGB and a Boolean mask. Blank mask paths denote normal images. Supply aligned grayscale masks with nonzero defects. Resize masks with nearest-neighbor interpolation.

## 三种预设 · Three profiles

以下为可修改的首版模板。函数仅读取冻结标记，不随机重抽，不改历史协议。

These are editable planning defaults. Selection reads frozen flags without resampling or changing past protocols.

| profile | 正常拟合与开发 · Normal fit and development | 评价 · Evaluation |
|---|---|---|
| quick 快速探索 | 每类分层约 20%，种子 17。About 20% per class, seed 17. | 优先正常开发诊断，已冻结的对照才读测试。Prefer normal diagnostics. Evaluate only frozen comparisons. |
| large 大样本验证 | 全量正常开发池，选定代表类别，种子 17。All development data for selected classes, seed 17. | 代表类别全部测试图。Complete tests for those classes. |
| full 全量验证 | 所有声明类别与可用正常池，17/29/41 按协议分别拟合。All declared classes, separate approved seeds. | 全部冻结正常与瑕疵测试，逐类逐种子。All frozen tests per class and seed. |

在每个角色及类别内用固定排序和固定种子保存嵌套成员。记录原图、网格、采样池、校准和测试的实际数量。全图拟合池仍可能限定 65536 个网格。只减少预测头样本和缩减码本拟合池是不同实验。

Freeze nested selections per role and fabric using stable ordering and a fixed seed. Record actual counts for images, grids, sampled features, calibration and tests. Full image coverage may still use a 65,536-grid reservoir. Reducing head training and reducing codebook training are distinct interventions.

N_fit 拟合原型，N_val 决定正常容量与参数，cal0 可估计评分权重，cal1 可独立校准，N_eval 与 A_eval 仅作冻结测试。历史若复用 N_val 校准须标明。模型比较共享 ID。不得用测试选参数。

N_fit fits prototypes. N_val selects capacity on normals. cal0 can estimate weights and cal1 can calibrate independently. N_eval and A_eval are frozen tests. Disclose validation reuse. Match IDs across models. Never tune on the test set.
