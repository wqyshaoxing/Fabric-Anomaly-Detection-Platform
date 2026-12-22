# ZJU-Leaper 数据协议 · Data protocol

使用 [ZJU-Leaper](https://nico-zck.github.io/zju-leaper/) 官方 P1–P15。按织物独立抽样。P16–P19 暂不纳入。三档只改变正常训练池的用量，官方 normal.test 和 defect.test 全部保留。defect.train 只登记，不用于拟合、验证或评价。

Use official patterns P1–P15 only. Sample independently within each fabric. Keep both official test populations intact at every scale. Inventory defect.train for traceability and exclude it from fitting, validation and evaluation.

| 方案 · Profile | 正常池比例 · Fraction | 组数 · Groups | 每组模型种子 · Model seeds per group | 每类运行次数 · Runs per class |
|---|---:|---:|---|---:|
| 全量验证 full | 100% | 3 | 17, 29, 41 | 9 |
| 半量验证 half | 50% | 3 | 17, 29, 41 | 9 |
| 快速迭代 quick | 20% | 3 | 17 | 3 |

快速迭代允许只用第一组，计一次。半量用于验证初步正信号。全量用于正式对照。单组是三组之一，无需重复执行。各档测试集相同，减少拟合数据不减少测试成本。重复查看测试结果影响盲测声明，不据测试调参。

Quick mode can use group 1 alone. Reuse it when expanding to all three groups. Half checks promising observations. Full is the main comparison. Test cost stays fixed. Repeated evaluations do not constitute new blind tests. Never tune on test data.

## 划分 · Assignment

组 1/2/3 的划分种子分别为 101/202/303，与模型种子分开。按原图字符串 ID 保留前导零，按 SHA256(seed/fabric/image_id) 字节序升序排列官方 normal.train。取前 n 张，n 为原数量乘比例后四舍五入。随机排序前缀实现均匀无放回抽样。同一组的三个规模嵌套，不同组可交叠。

Split seeds 101/202/303 are independent of model seeds. Sort normal.train by SHA256 of the UTF-8 string seed/fabric/image_id, preserving ID leading zeros. Select the first n rows, rounding half up. This implements uniform sampling without replacement by pseudorandom ranking. Scales nest within a group. Groups may overlap.

从 1 起的随机排名中，第 3、8、13……张进入验证，其余已选图进入训练，验证数为最接近 n/5 的整数。增大规模时已有训练图不会转入验证。验证图可按协议校准，复用必须注明，没有额外扣出校准集。

One-based random ranks 3, 8, 13, … enter validation. The rest of the selected prefix trains the model. This rounds validation to the nearest fifth while preserving roles across nested prefixes. Disclose validation reuse for calibration. No additional calibration split is reserved.

## 映射 · Mapping

[执行入口 · Agent contract](../AGENTS.md) · [实现 · Code](../fabric/splits.py) · [虚构最小清单 · Synthetic CSV](../examples/manifest.csv)

| 文件 · File | 键与内容 · Keys and content |
|---|---|
| catalog.csv | fabric + image_id 为主键。source、图像与掩码相对路径、文件与官方划分 SHA256。Source roles, relative paths and file and split hashes. |
| maps/{profile}_{group}.csv | 每张原图一行。官方角色、随机排名、目标角色、规模、组号、划分种子。One row per original, including source, rank, assigned role, profile, group and split seed. |
| maps/counts.csv | 各类各组角色数量。Role counts by fabric and group. |
| maps/jobs.csv | 运行组合、模型种子、映射文件、映射及总表哈希。Model seeds, mapping names and SHA256 fingerprints. |

N_fit 训练，N_val 验证，N_eval 正常测试，A_eval 瑕疵测试，unused 未抽中，excluded 官方瑕疵训练图。映射直接关联总表。以字符串读取 image_id，模型种子不得改变映射。

N_fit trains, N_val validates, N_eval and A_eval test normal and defective images. Unselected normal training images are unused. Official defective training images are excluded. Join with the catalog using string IDs. Model seeds never affect assignment.

catalog(root, output) 读取本地官方目录，生成原始清单。build(catalog, output) 生成九张映射和两张索引。select(catalog, mapping, fabric, role) 返回已关联字典列表。load(root, row) 返回 RGB uint8 图与非零为真的布尔掩码，正常图掩码全假。

catalog reads the official local directory. build writes nine maps and two indexes. select returns joined row dictionaries. load returns RGB uint8 images and Boolean nonzero masks, empty for normal images. v0.1 profile flags are retired. The example demonstrates schema only and omits real hashes.

正式运行先调用 fabric.verify.verify(catalog, maps)，再以 check_masks(scores, masks, rows) 核对测试次序对应的掩码、角色和形状。禁止优化模式。样例 CSV 只用于演示，不能通过正式全量核查。

Before a study, run fabric.verify.verify(catalog, maps) and then check_masks(scores, masks, rows) on test rows aligned by ID. Use Python without optimization. The minimal example CSV is intentionally insufficient for full verification.
