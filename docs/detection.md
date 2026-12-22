# 检测指标与接口 · Detection metrics and API

## 输入与输出 · Inputs and outputs

[metrics.py](../fabric/metrics.py) 接受同一类别、种子、模型、处理流程的最终分数。测试包含正常与瑕疵两类。所有比例越高越好，误报率除外。基率和实际预算是描述量。

Use final scores for one fabric, seed, model and pipeline with both normal and defective test images. Higher is better for detection, lower for false alarms. Prevalence and achieved budgets are descriptive.

- top(maps) → 每图最高 ceil(HW×0.01) 个分数的均值，长度 N。Mean of the highest ceil(HW×0.01) scores per image.
- calibrate(normal, q=.99) → (图像阈值, 像素阈值)，分别为正常图像分数和全部正常像素的线性分位。Returns separate linear quantiles of normal image and pooled pixel scores.
- evaluate(scores, masks, thresholds) → image、pixel 两个排序字典和五项工作点率。Returns two ranking dictionaries and five operating rates.
- pixels(scores, masks) → 单独的像素和区域字典。仅瑕疵图分析也须有背景。Pixel and region metrics alone require background even on defect-only subsets.
- curve(positive, negative) → (排序字典, FPR 路径, 正例升序分数组号)。输入一维。One-dimensional scores in, ranking dictionary, FPR path and ascending positive-score group IDs out.
- components(mask) 返回二维 8 连通标号。weights(masks) 返回每个正像素所在区域面积的倒数。area(x,y,limit) 对从零开始覆盖上限的非降横轴做截断归一积分。Components label 8-connected regions per image. Weights are inverse component areas. Area integrates a nondecreasing curve from zero to the specified limit and normalizes it.

## 排序与误报预算 · Ranking and operating budgets

图像每图一个分数。像素全体合并，正例为瑕疵，负例同时含正常图与瑕疵图背景。HIGH 图内专用评价须另标。

Use one score per image. Pool pixels globally. Negatives include normal images and unmarked background in defective images. Label HIGH-only analyses separately.

| 键 · Key | 定义与用途 · Definition and use | 限制 · Limit |
|---|---|---|
| image.auroc / pixel.auroc | 正例胜负例的概率，平局半分。Probability a positive outranks a negative, half credit for ties. | 图像排序好不保证定位，整体面积不保证低误报。Image ranking cannot certify localization or low-FPR quality. |
| image.ap / pixel.ap | AP = Σ ΔRecall × Precision，按同分组更新。Precision at each recall increment. | 依赖正例比例 prevalence，不等于梯形 PR 面积。Depends on prevalence and differs from trapezoidal PR area. |
| fpr90 / fpr95 ↓ | 达到至少 90% / 95% 召回的最小 FPR。Minimum FPR reaching target recall. | 同报 recall90 / recall95。Ties can overshoot. Report achieved recall. |
| tpr001 / tpr01 / tpr05 ↑ | 误报不超过 0.1% / 1% / 5% 时的最大召回。Maximum recall within each FPR budget. | used_fpr001 / 01 / 05 记录达到该召回的最低代价。Actual minimum cost at achieved recall. |
| pixel.aupro30 / aupro05 ↑ | 每个真实区域内检出比例等权平均得到 PRO。对背景 FPR 从 0 到 a 积分后除 a。Mean component coverage integrated to a = 0.30 or 0.05, divided by a. | 衡量覆盖，不计实例一对一匹配。Coverage does not measure one-to-one instance detection. |

ROC 预算点扫描测试排序，不依赖预先固定的阈值。并列整组跨过，预算点不插值。只有 20 张正常图时，1% 预算最多允许零张误报。AUPRO 积分则保留垂直段并在边界线性插值。

Budget points sweep held-out scores without a preselected threshold. Ties move together. With 20 negatives a 1% budget allows zero false alarms. Only the AUPRO integral interpolates its boundary and retains vertical segments.

## 固定工作点 · Frozen operating point

分数严格大于各自阈值才报警。image_fpr 和 image_recall 的分母分别是正常与瑕疵图数。normal_pixel_fpr、background_fpr、pixel_recall 分别以正常图像素、瑕疵图内标注外像素、瑕疵像素为分母。这五项回答实际阈值如何工作。q99 不保证测试误报等于 1%。

Alarm only above the corresponding threshold. The five denominators are normal images, defective images, normal-image pixels, unmarked pixels in defective images and defect pixels. These measure actual operating behavior. Calibration q99 does not guarantee 1% test FPR.

## 面积分层 · Size strata

[by_size(scores, masks, thresholds, cuts=(100,400,800))](../fabric/size.py) → 每档一条字典。按评价掩码 8 连通区域面积分为 1–100、101–400、401–800、≥801 像素。注明分辨率，不跨分辨率直接解释物理大小。

Returns one dictionary per interval using 8-connected areas in evaluation pixels. Report resolution. Pixel areas cannot establish physical sizes across resolutions.

- min_area / max_area 为含端点边界，None 无上限。regions / pixels 为该档区域和像素数。pixel_recall 按像素，pro 按区域。aupro05 / aupro30 共用全体背景，其他档瑕疵不作背景。Inclusive bounds, None for no upper limit. Counts, pixel-weighted recall and equal-region coverage use only that bin. AUPRO shares global background and excludes other defects from negatives.
- images 按每图最大区域归档。image 与 image_recall 使用对应瑕疵图，排序共用全部正常图。没有样本的指标省略。Images enter once by largest region. Image ranking uses all normal images. Empty groups omit undefined metrics.
- 各档 AUPRO 按区域数加权恢复总 AUPRO。像素召回按正像素数加权恢复。小区域覆盖低时，高像素 AUROC 仍可能成立。Region counts recover overall AUPRO by weighted averaging. Positive pixel counts recover pixel recall. High pixel AUROC can coexist with poor small-region coverage.
