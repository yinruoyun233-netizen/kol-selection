# 软筛选

对通过硬筛选的达人进行五维度打分，每个维度 1-10 分，输出分数、证据和推理链。

## 输入

读取 `output/hard_filter_result.json` 中 `passed` 列表的达人数据（原始数据来自 `data/sample_kols.json`）。

如果输入文件不存在或格式异常，输出错误原因并停止，不要猜测或补全数据。

## 评分方式：从案例中理解标准

**在评分之前，必须先读取以下五个 exemplar 文件：**

- `exemplars/content_quality.json` — 内容质量评分案例
- `exemplars/interaction.json` — 互动真实度评分案例
- `exemplars/commercial_fit.json` — 商业适配度评分案例
- `exemplars/fan_profile.json` — 粉丝画像匹配评分案例
- `exemplars/growth_trend.json` — 成长性评分案例

**核心原则：从案例理解评分逻辑，尤其是边界案例（如7分vs8分的差异），不要只看文字定义。** exemplar 中的 `key_signals` 字段描述了决定分数的关键信号，这是你需要迁移到新达人上的判断模式。

## 五个维度及权重

| 维度 | 权重 | 核心判断 |
|------|------|---------|
| 内容质量 | 30% | 制作水准与辨识度 |
| 互动真实度 | 25% | 评论真实性，有无刷量 |
| 商业适配度 | 20% | 是否适合美团品牌，粉丝对商单的接受度 |
| 粉丝画像匹配 | 15% | 地域/年龄/消费力是否匹配目标人群（25-35岁，一二线城市，中等消费力） |
| 成长性 | 10% | 涨粉趋势是否稳定健康 |

## 推理要求

对每个维度，必须按以下顺序输出，不得跳步：
1. **我看到了什么**：列出用于判断的原始信号（评论内容、互动率数字、商单情况等）
2. **这些信号说明什么**：对照 exemplar 的 `key_signals`，解释信号背后的含义
3. **得分及理由**：给出分数，说明为什么是这个分而不是更高或更低

## 推荐等级判定

- **recommend**：加权总分 ≥ 7.0 且无维度 ≤ 4
- **cautious**：加权总分 6.0–6.9，或有任一维度 ≤ 4
- **reject**：加权总分 < 6.0，或有两个以上维度 ≤ 4

## 输出

将结果写入 `output/soft_score_result.json`：

```json
{
  "scored": [
    {
      "kol_id": "kol_001",
      "kol_name": "美食探店小王",
      "scores": {
        "content_quality": {
          "score": 8,
          "reasoning": "看到了什么：近10条笔记均为4K探店视频，有统一片头logo，评论区出现'拍得太好了''风格好喜欢'。\n这说明什么：统一片头=有策划投入；审美类评论=粉丝认可制作水准，对照content_quality exemplar中9分案例，差异在于辨识度略弱，定8分。"
        },
        "interaction_authenticity": {
          "score": 7,
          "reasoning": "看到了什么：互动率3.5%，评论内容包含'在哪呀''求链接'等追问，评论时间分散。\n这说明什么：互动率在正常区间；评论有真实消费意图；对照interaction exemplar中8分案例，差异在于偶见模板化评论，定7分。"
        },
        "commercial_fit": {
          "score": 8,
          "reasoning": "..."
        },
        "fan_profile_match": {
          "score": 6,
          "reasoning": "..."
        },
        "growth_trend": {
          "score": 7,
          "reasoning": "..."
        }
      },
      "weighted_total": 7.45,
      "recommendation": "recommend"
    }
  ]
}
```
