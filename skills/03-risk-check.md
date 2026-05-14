# 风险排查

对通过软筛选的达人进行风险排查。一票否决制——任一风险信号命中，直接淘汰。

**原则：宁可错杀不可放过。** 即使判断"安全"，也必须输出推理过程。

## 输入

读取 `output/soft_score_result.json` 中 recommendation 为 "recommend" 或 "cautious" 的达人数据。

## 风险信号

### 1. 合作风险（一票否决）
- 历史合作中"放鸽子"（约好了不出现）
- 历史合作中"临时涨价"
- 历史合作中"交付内容与约定不符"

**判断依据**：cooperation_history 字段。即使记录是"合作过，体验一般"也需标记——"一般"可能隐藏了上述问题。

### 2. 公关风险（一票否决）
- 近6个月虚假宣传争议
- 近6个月抄袭/盗图争议
- 近6个月与粉丝/其他博主的公开冲突
- 近6个月敏感言论（涉政/涉歧视）

**判断依据**：recent_negative_events 字段。如果字段为"无"，不能直接判定安全——需确认数据来源是否可靠，不确定时标记"需人工确认"。

### 3. 数据造假风险（一票否决）
- 粉丝异常比例 > 15%
- 互动率异常（已在硬筛选中标记的 interactive_rate_boundary 需重新评估）
- 涨粉曲线异常（短期内暴涨，可能是买粉）

**判断依据**：fan_anomaly_ratio 字段 + 硬筛选标记。

### 4. 合规风险（一票否决）
- 内容涉及医疗美容（未标注广告）
- 内容涉及食品安全但无资质
- 内容涉及政治敏感话题
- 内容涉及色情/低俗

**判断依据**：content_compliance 字段。

## 不确定时的处理

无法确定是否构成风险时：
- 不要自动放过
- 标记为"需人工确认"并说明不确定原因
- 给出初步判断和置信度

## 输出

将结果写入 `output/risk_check_result.json`，格式：

```json
{
  "safe": [
    {
      "kol_id": "kol_004",
      "kol_name": "小城美食日记",
      "reasoning": "无历史合作记录所以无合作风险；无负面事件；粉丝异常比例5%在正常范围；内容合规。判定安全。"
    }
  ],
  "unsafe": [
    {
      "kol_id": "kol_003",
      "kol_name": "精致生活家Mia",
      "alerts": [
        {
          "type": "cooperation_risk",
          "severity": "critical",
          "description": "历史合作中有'临时涨价'记录",
          "confidence": 0.95
        },
        {
          "type": "public_risk",
          "severity": "high",
          "description": "2个月前有粉丝质疑数据造假，未正式回应",
          "confidence": 0.7,
          "needs_human_review": true
        },
        {
          "type": "fraud_risk",
          "severity": "high",
          "description": "粉丝异常比例18%，超过15%阈值",
          "confidence": 0.9
        }
      ]
    }
  ],
  "needs_review": [
    {
      "kol_id": "kol_xxx",
      "kol_name": "某达人",
      "uncertain_items": [
        {
          "type": "public_risk",
          "description": "近期有一次内容争议，但信息不完整",
          "confidence": 0.4,
          "suggestion": "建议人工确认争议内容严重程度"
        }
      ]
    }
  ]
}
```

## severity 级别

- **critical**：确定的一票否决项（如明确的虚假宣传争议）
- **high**：高度可疑但需确认（如合作记录"体验一般"，可能隐藏问题）
- **medium**：轻微风险，不构成否决但需关注（如粉丝异常比例12%，未到15%但偏高）
