# 软筛选

对通过硬筛选的达人进行五维度打分。每个维度 1-10 分，必须给出分数和具体证据。

## 输入

读取 `output/hard_filter_result.json` 中 passed 列表的达人数据（来自 `skills/data/sample_kols.json`）。

## 评分案例

在评分前，先读取以下 exemplar 文件理解评分标准：

- `skills/exemplars/content_quality.json` — 内容质量评分案例
- `skills/exemplars/interaction.json` — 互动真实度评分案例
- `skills/exemplars/commercial_fit.json` — 商业适配度评分案例

**原则：从案例中理解标准，不要机械套用文字定义。边界案例（7分vs8分）才是你需要学的东西。**

## 五个维度及权重

| 维度 | 权重 | 核心判断 |
|------|------|---------|
| 内容质量 | 30% | 制作水准 + 辨识度。有统一风格和策划感的>画面清晰但无辨识度的>手机随手拍的 |
| 互动真实度 | 25% | 评论是否真实，有无刷量。看评论内容相关性>看互动率数字 |
| 商业适配度 | 20% | 是否适合美团品牌。商单品类一致性 + 粉丝对商单的接受度 |
| 粉丝画像匹配 | 15% | 地域/年龄/消费力是否匹配目标人群（25-35岁，一二线城市，中等消费力） |
| 成长性 | 10% | 涨粉趋势是否稳定 |

## 关键业务判断（domain knowledge）

以下是通用评分标准里不会写的东西，来自实际筛选经验：

- **互动率 > 5% 要警惕** — 正常美食博主在 2-4%，超过5%可能是刷的，除非内容确实非常优质
- **看评论不看点赞** — 点赞便宜好刷，评论内容是否在真正讨论才反映真实互动
- **辨识度 > 粉丝量** — 10w粉但有辨识度的达人，比50w粉但内容同质化的效果好
- **商单密度 > 40% = 粉丝疲劳** — 近3个月商单占比超过40%，推广效果打折
- **评论时间分布** — 真实评论分散在发帖后数天内，刷量集中在1小时内

## 输出

将结果写入 `output/soft_score_result.json`，格式：

```json
{
  "scored": [
    {
      "kol_id": "kol_001",
      "kol_name": "美食探店小王",
      "soft_score": {
        "content_quality": {
          "score": 8,
          "evidence": "近10条笔记4K画面，有统一片头，评论区常见'拍得太好了'"
        },
        "interaction_authenticity": {
          "score": 7,
          "evidence": "评论内容相关，互动率3.2%正常范围，但有1条疑似水军评论"
        },
        "commercial_fit": {
          "score": 9,
          "evidence": "已有3个本地生活商单，粉丝反馈正面，商单风格统一"
        },
        "fan_profile_match": {
          "score": 6,
          "evidence": "粉丝18-25岁为主，与目标25-35岁有偏差"
        },
        "growth_trend": {
          "score": 7,
          "evidence": "近3个月月均涨粉1.2万"
        }
      },
      "weighted_total": 7.6,
      "recommendation": "recommend"
    }
  ],
  "recommendation_threshold": {
    "recommend": "加权总分 ≥ 7.0 且无维度 ≤ 4",
    "cautious": "加权总分 6.0-6.9 或有维度 ≤ 4",
    "reject": "加权总分 < 6.0 或有两个以上维度 ≤ 4"
  }
}
```

recommendation 字段根据加权总分和各维度最低分自动判断：
- **recommend**：加权总分 ≥ 7.0 且无维度 ≤ 4
- **cautious**：加权总分 6.0-6.9 或有任一维度 ≤ 4
- **reject**：加权总分 < 6.0 或有两个以上维度 ≤ 4
