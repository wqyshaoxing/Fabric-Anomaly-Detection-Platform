# 配对统计推断 · Paired inference

[函数 · Functions](../fabric/stats.py) · [完整示例 · Example](../examples/compare.py)

比较同一批原图上冻结的两种算法 A、B。事先指定主指标、比较族、显著性水平、重复次数和方向。报告 B−A、区间、原始与校正 p 值、样本数及不一致对数。0.01 的率差等于 1 个百分点。

Compare frozen A and B on aligned originals. Prespecify primary outcomes, comparison family, significance level, repeats and direction. Report B−A, interval, raw and adjusted p-values, sample size and discordant counts. A rate difference of 0.01 is one percentage point.

### Bootstrap

bootstrap(delta, strata, repeats=2000, seed=17, confidence=.95) → effect, low, high。strata 为一维分层数组，例如正常与瑕疵标签。每层等量有放回抽原图。delta(indices) 在同一索引上重新计算 B−A，重复索引要保留。区间取经验百分位。

Resample original images with replacement within strata, preserving class counts. The callback recomputes both metrics on the same indices including duplicates. Returns observed effect and percentile limits. 固定训练与校准时仅反映测试抽样不确定性。Conditional on fixed training and calibration, this measures test sampling variability only.

### 配对置换 · Paired randomization

permutation(delta,n,repeats=9999,seed=17) → effect, p。delta(swap) 用长度 n 的布尔向量逐图交换两方法整套输出，再算差。双侧 p=(1+至少同样极端的次数)/(1+重复数)。

Swap complete predictions within each pair under exchangeability. Use the two-sided Monte Carlo fraction with a plus-one correction. 适用于 AUROC、AP、AUPRO 等统计量，要求交换假设成立。交换已冻结的报警决策时要连同各自阈值处理。For ranking or coverage, recompute the whole statistic. For operating decisions preserve each model’s calibration.

### McNemar 与 Holm · McNemar and Holm

mcnemar(a,b) 接受同序布尔成功数组，返回 gain、loss、双侧精确二项 p。瑕疵图以命中为成功，正常图以不报警为成功，分开计算。没有不一致对时 p=1。

Use matched Boolean successes. Test detection on positives and correct rejection on negatives separately. Gains and losses are discordant pairs. The exact two-sided binomial test uses p=1 with no discordance. 不适合直接检验连续 AUC。This does not test continuous ranking statistics.

holm(p) 接受同一预设比较族的原始 p 值，按升序乘剩余假设数，累积最大、封顶 1 后恢复原序。

Holm restores original order after a running maximum of scaled ordered p-values capped at one. It controls family-wise error across the declared family. 不修复事后挑选。It cannot undo post-hoc selection.

同图像素、区域、增强副本不可充作独立重复。若织物卷或视频序列存在相关性，回调应以整组为单位再展开。多个种子的相同测试图也不可重复计数。小样本、极端分位数、离散工作点的区间可能不稳定。p 值不能证明机制，也不能代表工程价值。

Keep all pixels, regions and augmentations of an original together. Resample rolls or sequences as clusters when needed. Do not count repeated seeds as new images. Small samples, extreme quantiles and discrete operating points may give unstable intervals. A p-value establishes neither mechanism nor practical relevance.
