# 平台范围 · Release scope

v0.2.0 新增[真实瑕疵逃逸率](escape.md)，原配对诊断独立保留。Adds the [observed defect escape rate](escape.md) separately from paired diagnostics.

v0.1.0 提供 NumPy、SciPy 和 Pillow 参考实现。真实数据需用户自行合法取得。演示与测试仅用合成数据。

Reference implementation with NumPy, SciPy and Pillow. Obtain real datasets under their respective terms. Examples and tests use synthetic inputs.

本版约定非空正负样本，有限浮点分数，布尔掩码和有效分母。CV 均值、尾比中位数、查询残差和、谱能量等分母为零时，上层报告应标 NA 并注明原因。大规模评测需预留全局背景排序内存。按类别逐次运行，不能平均分批 AUC 替代全局指标。

Supply both classes, finite scores, Boolean masks and valid denominators. Mark undefined ratios as NA with a reason, including zero mean, median, queried residual mass or spectral energy. Allow memory for global background sorting. Evaluate one class at a time and keep pooled metrics intact across batches.

每次记录数据版本、划分与代码哈希、权重、种子、类别、网格和分辨率、原型学习、后处理、阈值来源、环境、时延边界及失败。新指标须补充双语定义、输入输出、分母、解释边界和解析或枚举测试。

Record dataset, split and code hashes, weights, seeds, fabric, stride, resolution, prototype policy, postprocessing, calibration, environment, timing boundaries and failures. Add bilingual definitions, inputs, outputs, denominators, limitations and analytic or enumerated tests for new metrics.

参考背景 · Background reading

- [Fawcett, 2006 · ROC](https://doi.org/10.1016/j.patrec.2005.10.010)
- [Davis & Goadrich, 2006 · Precision–Recall and ROC](https://doi.org/10.1145/1143844.1143874)
- [Bergmann et al., 2021 · Industrial anomaly detection](https://doi.org/10.1007/s11263-020-01400-4)

阈值并列、面积分层和预算采样以本仓库定义为准。未声明与外部实现逐位一致。

Tie handling, size bins and budget sampling follow this repository’s definitions. Bitwise parity with external implementations has not been established.
