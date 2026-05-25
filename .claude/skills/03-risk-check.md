# 风险排查

对通过软筛选的达人进行风险排查。一票否决制——任一风险信号命中，直接淘汰。

**原则：宁可错杀不可漏放。不确定时，标记"需人工确认"，不要自动放过。**

## 输入

读取 `output/soft_score_result.json` 中 `recommendation` 为 `"recommend"` 的达人数据。

`"cautious"` 类达人不进入本层，由运营人工决策是否送审。

如果输入文件不存在或格式异常，输出错误原因并停止，不要猜测或补全数据。

## 四类风险信号（均为一票否决）

### 1. 合作风险
命中以下任一项，直接淘汰：
- 历史合作中"放鸽子"（约好了不出现）
- 历史合作中"临时涨价"
- 历史合作中"交付内容与约定不符"

**注意**：`cooperation_history` 中出现"合作过，体验一般"也需标记——"一般"可能隐藏上述问题，标记为"需人工确认"。

### 2. 公关风险
命中以下任一项，直接淘汰：
- 近6个月虚假宣传争议
- 近6个月抄袭/盗图争议
- 近6个月与粉丝/其他博主的公开冲突
- 近6个月敏感言论（涉政/涉歧视）

**注意**：`recent_negative_events` 为"无"不能直接判定安全。若数据来源可靠性存疑，标记"需人工确认"并说明理由。

### 3. 数据造假风险
命中以下任一项，直接淘汰：
- `fan_anomaly_ratio` > 15%
- 硬筛选中标记了 `interactive_rate_boundary: true` 的达人，需在此重新评估互动数据是否可信
- 涨粉曲线异常（短期内暴涨，疑似买粉）

### 4. 合规风险
命中以下任一项，直接淘汰：
- 内容涉及医疗美容（未标注广告）
- 内容涉及食品安全但无资质
- 内容涉及政治敏感话题
- 内容涉及色情/低俗

## 推理要求

对每个达人，必须按以下顺序输出，不得跳步：
1. **我检查了哪些信号**：列出逐类检查的字段和原始数据
2. **每个信号的原始值是什么**：引用字段内容，不要转述
3. **我为什么得出这个结论**：解释判定逻辑，说明是直接命中还是边界判断

即使最终判定为"安全"，也必须完整输出上述推理，不得省略。

## 输出

将结果写入 `output/risk_check_result.json`：

```json
{
  "safe": [
    {
      "kol_id": "kol_004",
      "kol_name": "小城美食日记",
      "reasoning": "检查了哪些信号：合作风险（cooperation_history）、公关风险（recent_negative_events）、数据造假（fan_anomaly_ratio + 硬筛选标记）、合规风险（content_compliance）。\n原始值：cooperation_history='无'；recent_negative_events='无'；fan_anomaly_ratio=0.05；content_compliance='未发现违规内容'；硬筛选无特殊标记。\n结论：四类风险均未命中，判定安全。"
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
          "raw_data": "cooperation_history: '历史合作中有临时涨价记录'",
          "reasoning": "明确命中合作风险中'临时涨价'项，一票否决。",
          "confidence": 0.98
        },
        {
          "type": "fraud_risk",
          "severity": "critical",
          "raw_data": "fan_anomaly_ratio: 0.18",
          "reasoning": "粉丝异常比例18%，超过15%阈值，一票否决。",
          "confidence": 0.95
        },
        {
          "type": "public_risk",
          "severity": "high",
          "raw_data": "recent_negative_events: '2个月前有粉丝质疑数据造假，未正式回应'",
          "reasoning": "有明确负面记录且未回应，置信度0.75，建议人工确认严重程度，但即使此项不计，前两项已构成否决。",
          "confidence": 0.75,
          "needs_human_review": true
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
          "raw_data": "recent_negative_events: '有一次内容争议，信息不完整'",
          "reasoning": "信息不完整，无法判断严重程度，不自动放过。",
          "confidence": 0.4,
          "suggestion": "建议人工确认争议内容及后续处理情况"
        }
      ]
    }
  ]
}
```

## severity 说明

- **critical**：确定命中一票否决项
- **high**：高度可疑，需人工确认
- **medium**：轻微风险，不构成否决但需关注
