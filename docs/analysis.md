# 机制分析接口 · Mechanism analysis API

[analysis.py](../fabric/analysis.py) 以 NumPy 数组为输入。按同一特征空间、空间范围和数据角色分别统计。

Use NumPy arrays. Keep feature space, spatial scope and data role explicit for every comparison.

## 从特征到残差 · From features to residuals

- field(layers) → (理论宽度, 步长)。每层给 (核宽, 步长, 空洞率)。初始宽度和跳距为 1，每层增加 (k−1)dj，再令 j 乘步长。分支分别算。Theoretical support grows by (k−1)dj per layer before multiplying jump j by stride. Calculate each branch separately.
- radius(energy, center, fraction=.9) → 以 (行,列) 为中心，覆盖二维非负影响能量指定比例的最小欧氏半径。须指定目标输出、梯度平方或干预定义。Smallest radius enclosing a specified fraction of nonnegative energy around (row,column). Declare target and gradient or perturbation measure. Theoretical reach cannot establish effective influence. 理论可达范围不能证明实际使用了上下文。
- match(features, centers) → (最近码字索引, 每维均方残差)，输入 G×D 与 K×D，逐坐标平方差求和除 D。一次分配 G×K，较大输入按行分块。Returns nearest indices and squared Euclidean distances divided by D. Chunk rows for large G×K. 正常平均残差反映拟合程度，不直接说明异常检出。Normal fit error cannot establish detection quality.
- score_map(grid, size=(512,512), sigma=8) → 二维网格双线性放大、反射边界高斯平滑后的浮点图。Bilinear resizing plus Gaussian smoothing with reflected boundaries. 与其他后端比较前核对边界及数值。Verify kernel and boundary conventions across backends.
- improvement(loss) → 相邻相对下降 (前值−后值)/前值。按容量和按迭代分别传入，不合并。Adjacent relative decreases. Separate capacity and iteration curves. Negative means deterioration. 负值表示退化，正常收敛不等于测试最优。

## 原型支持与配对诊断 · Support and paired diagnostics

support(ids,k) 接受按图排列的整数码字，范围 0 到 k−1。count 为每码字格数，empty 为空码率，effective_k 为 exp(−Σp log p)，p 是占用比例。images 为支持图数，per_image 为 N×K 格数。大量格可能来自同一张图。跨图支持只作诊断。

Supply integer assignments grouped by image. Outputs are counts, empty fraction, occupancy perplexity, distinct supporting images per center and per-image counts. Many hits may come from one image. Support alone does not validate an early-stop rule.

真实瑕疵的[异常逃逸率](escape.md)直接用正常和瑕疵距离计算。旧目录键 escape_drop 现称 reassignment_drop，仅用于配对干预。

Use [escape rate](escape.md) on observed normal and defective distances. The old registry key escape_drop is now reassignment_drop, reserved for paired interventions.

paired(clean,changed,centers) 需要同位置干净与扰动特征 G×D。response 是特征改变量平方均值，在实际目标和未修改邻居分别统计。base 为原量化误差，locked 固定原码字，free 重新匹配，switched 的均值是换码率，drop = locked − free ≥ 0。

Use aligned clean and modified features. Measure mean squared feature change separately on targets and unmodified neighbors. Base is clean error, locked keeps the original center, free rematches. Average the switch flag for switch rate. Drop measures absorbed residual.

若原误差向量为 ε，特征变化为 δ，locked−base = response + 2εᵀδ/D，可能为负。换码未必漏检，真实图没有干净配对时无法识别此反事实。

The cross term can make the locked increment negative. Reassignment need not cause a miss. Unpaired real defects cannot identify this counterfactual.

## 分位与尾部 · Quantiles and tail overlap

quantiles(values) 返回以概率为键的线性经验分位数。

Returns linear empirical quantiles keyed by probability.

0.0001 · 0.001 · 0.01 · 0.05 · 0.10 · 0.25 · 0.50 · 0.75 · 0.90 · 0.95 · 0.99 · 0.999 · 0.9999

tails(normal, defect, q=.99) 在同级分数上比较正常与瑕疵。正常图像素和瑕疵图背景应分别调用。默认比较正常 q99 和瑕疵 q01，传 q=.95 比较 q95 与 q05。非对称组合用 quantiles 单独取值。

Compare like scores. Analyze normal images and defect-image backgrounds separately. Defaults pair q99 with q01. Use q=.95 for q95 versus q05. For asymmetric pairs use quantiles directly.

| 键 · Key | 用途 · Meaning | 边界 · Limit |
|---|---|---|
| high, low | 正常 Q(q)、瑕疵 Q(1−q)。Normal high and defect low quantiles. | 极端分位需报告样本量。Report sample size for extremes. |
| gap, ratio | low−high、low/high。间隔和相对尺度。Signed margin and relative separation. | 正间隔不保证全部分离。Positive gaps do not guarantee perfect separation. |
| overlap | max(0, high−low)，分位区间相交方向的宽度。Quantile crossing width. | 有量纲，不能解释为分布重叠概率。Scale dependent, not probability mass. |
| below, above | P(瑕疵≤high)、P(正常>low)。两侧越界率。Two directional tail fractions. | 测试分位为回顾性描述。Test-derived quantiles are retrospective. |
| cv, tail_ratio | 正常总体标准差/均值、high/正常中位数。Relative dispersion and upper tail. | 更集中不能保证排序改善。Less dispersion need not improve ranking. |

channels(x) 输入 M×D，D≥2。使用总体协方差 C。diagonal = tr(C)/D²，joint = (ΣC−tr(C))/D²，之和为通道平均的方差。participation = tr(C)²/ΣC²。分别对特征、残差、平方残差调用。

For M×D inputs, the diagonal and cross-channel terms sum to the variance of the channel mean. Participation measures second-order spread. Analyze features, signed errors and squared errors separately. 参与率不能视作语义或判别维数。Participation cannot count discriminative dimensions.

## 配对与代价 · Pairing and cost

- coverage(alarm,mask) → 单图各连通域命中像素比例，按标签顺序。Per-component coverage for a 2D Boolean alarm and mask. 比较同一标注，单点命中不代表可靠定位。A single hit cannot certify accurate localization.
- reduction(before,after,query) → rate 查询率、relative 查询位置总残差相对降幅、gated 未查询清零贡献、bank 查询降分贡献。若未查询位置清零，后两者之和等于全局均值下降。Returns query rate, relative queried mass reduction and two contributions normalized by total positions. They sum to mean reduction when unqueried scores are zero. 重新校准会改变召回。Recalibration may change recall.
- interaction(a1,a2,b1,b2) → (a2−a1, b2−b1, 两者之差)。Gains and difference in gains. 差距缩小可能因竞争者退化，误报率下降才有利。A narrowing gap can reflect a worse comparator. Lower false alarms are preferable.
- cost(centers,grids,batch,seconds) → bytes, coordinates, images_per_second, batch_seconds。中心字节数、每图 GKD 个穷举坐标、批吞吐与时长。Center bytes, exhaustive coordinates per image, throughput and batch time. 记录设备、批量、同步、预热及落地位置，批吞吐不能代替单图时延。Report device, batch, synchronization, warmup and output destination. Throughput cannot establish single-image latency.
