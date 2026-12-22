# 织物异常检测实验平台
# Fabric Anomaly Detection Platform

给定正常校准图、测试异常分数图与二值掩码，在同一口径下比较编码器、原型库和评分方法。核心函数只返回值，不打印、不写文件。

Compare encoders, prototype banks and scoring rules from normal calibration maps, test score maps and binary masks. Core functions return values without printing or writing files.

| 研究问题 · Question | 文档 · Guide | 实现 · Source |
|---|---|---|
| 如何管理数据与验证规模？ How are datasets and study sizes defined? | [数据与协议 · Data](docs/data.md) | [data](fabric/data.py) |
| 排序、低误报与小瑕疵定位如何量化？ How do we assess ranking, low false alarms and small defects? | [检测指标 · Detection](docs/detection.md) | [metrics](fabric/metrics.py) · [size](fabric/size.py) |
| 特征、量化与分数尾部如何联系？ How do representations, quantization and score tails interact? | [机制与接口 · Diagnostics](docs/analysis.md) | [analysis](fabric/analysis.py) |
| 多少真实瑕疵落在正常距离阈值以下？ What fraction of defects fall below normal distance thresholds? | [异常逃逸率 · Escape rate](docs/escape.md) | [escape](fabric/analysis.py) |
| 差异有多大、多可靠？ How large and uncertain are paired differences? | [统计推断 · Inference](docs/statistics.md) | [stats](fabric/stats.py) · [example](examples/compare.py) |
| 按标识查定义 · Lookup by key | [双语指标目录 · Metric registry](docs/METRIC_REGISTRY.json) | [tests](tests/) |

[智能体执行协议 · Agent contract](AGENTS.md) · [ZJU-Leaper P1–P15 划分 · Split generator](fabric/splits.py)

## 快速运行 · Quick start

Python 3.10+，在仓库根目录运行。演示使用合成数组，无需下载数据。

Run at the repository root with Python 3.10+. The demo uses synthetic arrays and needs no dataset.

```bash
python -m pip install -e .
python -m unittest discover -s tests
python -c "from examples.demo import demo; print(demo())"
```

## 接入模型 · Model integration

```python
from fabric.metrics import calibrate, evaluate
from fabric.size import by_size

thresholds = calibrate(normal_maps)
overall = evaluate(test_maps, masks, thresholds)
strata = by_size(test_maps, masks, thresholds)
```

输入均为 NumPy 数组。正常校准分数为 C×H×W，测试分数和布尔掩码为 N×H×W，分数越大越异常。每张瑕疵图至少有一处正像素，正常图掩码全假。函数要求有效分母与有限输入，比例均为 0–1。

Use NumPy arrays. Normal calibration scores have shape C×H×W. Test scores and Boolean masks share N×H×W. Higher scores indicate anomalies. Each defective image has positive pixels and each normal mask is empty. Supply finite inputs and valid denominators. Rates are fractions.

[合成示例 · Synthetic demo](examples/demo.py) · [清单模板 · Manifest](examples/manifest.csv) · [版本与边界 · Scope](docs/scope.md)

首版提供评价与机制分析，模型训练由各研究项目负责。真实数据、权重、个人路径和未公开结果均不入库。

This release covers evaluation and mechanism analysis. Research projects supply trained models. Raw data, weights, personal paths and unpublished results stay outside Git.
