# 数据字段说明

## 达人数据结构

每个达人的完整数据包含以下字段，分为结构化数据和非结构化数据两部分。

### 结构化数据（硬筛选用）

| 字段 | 类型 | 说明 | 示例 |
|------|------|------|------|
| kol_id | string | 达人唯一ID | "kol_001" |
| kol_name | string | 达人名称 | "美食探店小王" |
| follower_count | integer | 粉丝量 | 150000 |
| posts_last_7d | integer | 近7天发文数 | 3 |
| account_type | string | 账号类型 | "美食" |
| interaction_rate | float | 互动率（点赞+评论+收藏/粉丝量） | 0.032 |
| fan_anomaly_ratio | float | 粉丝异常比例 | 0.08 |

### 非结构化数据（软筛选用）

| 字段 | 类型 | 说明 |
|------|------|------|
| recent_posts | array | 近10条笔记（含标题、封面描述、评论样本） |
| cooperation_history | string | 历史合作记录 |
| commercial_history | string | 近6个月商单情况 |
| fan_profile | object | 粉丝画像（年龄/地域/消费力） |
| growth_trend | string | 近3个月涨粉趋势描述 |

### 风险排查数据

| 字段 | 类型 | 说明 |
|------|------|------|
| recent_negative_events | string | 近6个月负面事件 |
| content_compliance | string | 内容合规情况 |
