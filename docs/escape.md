# 异常逃逸率 · Anomaly escape rate

真实标注瑕疵中，有多少位置到正常库的最近距离低于正常参考阈值？使用同一冻结库分别计算两组距离，无需伪异常或原始匹配身份。

What fraction of labeled defect positions have a nearest-library distance below a normal reference threshold? Use the same frozen library for both populations. No synthetic defects or prior assignments are needed.

## 计算 · Computation

令 d(x) = min_b ‖x−b‖²/D，b 可为正常原型或正常特征。N 为正常参考位置，A 为真实瑕疵位置。按位置等权汇总，每个织物、模型、种子和尺度单列。

Let b range over normal centers or stored normal features. N denotes normal reference positions and A denotes labeled defect positions. Pool positions with equal weights within each fabric, model, seed and scale.

**T(q) = Qq(d(N)), ER(q) = count[d(A) < T(q)] / |A|.**

```python
from fabric.analysis import match, escape

_, normal = match(normal_features, bank)
_, test = match(test_features, bank)
rows = escape(normal, test[defect_grid])
```

输入为二维特征矩阵和同维库，defect_grid 为按行对齐的一维布尔标记。大型库分块求最近距离后再汇总，分位数在全部正常距离上计算一次。已有距离可直接传入 escape(normal, defect, levels=(.95,.99,.999,1.))。输入均为非空有限 NumPy 数组，单位须相同。

Inputs are feature matrices and a bank of the same width. Use a row-aligned Boolean defect mask. For large banks compute nearest distances in blocks and take one global quantile over pooled normal distances. Precomputed distances can be passed to escape directly as nonempty finite NumPy arrays in matching units.

每档返回 q、线性分位 threshold、normal_count、defect_count、严格低于阈值的数量 below、相等数量 ties 和比例 escape_rate。q=1 为正常最大值。大于阈值才报警时 miss_rate=(below+ties)/defect_count，与 tails 的 below 比例一致。相同阈值下，召回率为 1−miss_rate。

Each row reports the quantile, interpolated threshold, population sizes, strict count, ties and escape rate. q=1 is the sample maximum. For a strict greater-than alarm, miss_rate includes ties and equals the fraction called below in tails. Recall at that operating point equals one minus miss_rate.

本平台 ZJU 协议固定用 N_fit 建库、N_val 提供正常距离，A_eval 仅供冻结评价。用 fabric.verify.check_reference 核对实际入库和参考图记录。保存角色、SHA256、每档阈值和并列数量。

For this ZJU protocol use N_fit to build the bank and N_val to determine distance thresholds. Reserve A_eval for frozen evaluation. Call fabric.verify.check_reference on actual source rows and record roles, hashes, thresholds and ties.

## 解释 · Interpretation

- 事先固定正常参考集。优先独立正常校准图，避免同一特征入库后自匹配。正常测试图与瑕疵图内背景分别作事后诊断，不用来调参。Freeze the reference in advance. Prefer held-out normal calibration images without self-matches. Keep normal test images and defect-image backgrounds separate for retrospective analysis.
- 特征网格要写明掩码映射规则。逐像素距离图可用原始掩码。若输入上采样平滑后的分数，标明为像素级漏检分析。不可将网格距离与平滑后的像素阈值混用。Document how labels map to grids. Use aligned masks for pixel distances. Label smoothed maps as pixel-score diagnostics and keep thresholds on the same scale.
- 最大值受样本量和极端点影响。ER 随 q 非降。低 ER 表示该阈值下更多瑕疵越过正常范围，需同报独立正常误报。无法单独归因于表征、容量或匹配机制。The maximum depends on sample size and outliers. ER is nondecreasing in q. Lower ER means fewer defects strictly below the reference threshold. Report held-out false alarms and ties. ER cannot isolate representation, capacity or matching effects.
