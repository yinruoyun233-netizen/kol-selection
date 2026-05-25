# KOL Selection — 达人筛选 AI 工作流

基于 Claude Skill 的达人（KOL）智能筛选系统。从供应商提报的几百个达人中，通过三层筛选工作流（硬筛选 → 软筛选 → 风险排查），高效筛选出合适的合作对象。

## 设计思路

### 三层结构 + 上下文隔离

每层 Skill 只接收本层所需的信息，不向下传递全量数据，避免噪声干扰模型判断：

- **硬筛选**：纯数值判断，客观指标一刀切，快速淘汰明显不合格的达人
- **软筛选**：五维度打分，依赖 exemplar 将运营隐性经验传递给模型，处理"有没有辨识度""评论是不是真实的"这类难以用规则描述的判断
- **风险排查**：一票否决制，宁可错杀不可漏放，不确定时交回人工

### Exemplar 驱动的软筛选

软筛选不用文字规则描述评分标准，而是用真实案例（exemplar）传递评分逻辑。每个案例包含：
- 原始信号（评论内容、互动率数据等）
- 信号背后的含义（`key_signals`）
- 最终分数及边界判断理由

模型从案例中归纳标准，而不是机械套用规则，能处理规则无法覆盖的边界情况。

### Chain-of-Thought 强制推理

三个 Skill 均要求模型在输出结论之前，按固定格式输出完整推理过程（看到了什么 → 说明什么 → 得出什么结论）。这样做的目的是：
1. 让运营能快速定位模型判断是否合理
2. 暴露跳步推理，便于发现模型理解偏差
3. 错误 case 可以直接回喂到 exemplar 中，迭代成本低

## 工作流

```
蒲公英爬虫抓取达人数据
        │
        ▼
  /01-hard-filter ──→ 淘汰不合格达人（粉丝量/活跃度/品类/互动率）
        │
        ▼
  /02-soft-score ──→ 五维度打分（内容质量/互动真实度/商业适配度/粉丝画像/成长性）
        │                           ↑
        │              exemplar 文件驱动评分标准
        ▼
  /03-risk-check ──→ 一票否决（合作风险/公关风险/数据造假/合规风险）
        │
        ▼
   输出推荐列表（JSON）
        │
        ▼
   运营确认 ──→ 误推/漏推 case 回喂 exemplars/ ──→ 下轮更准
```

## 项目结构

```
kol-selection/
├── .claude/skills/
│   ├── 01-hard-filter.md      # 硬筛选 Skill
│   ├── 02-soft-score.md       # 软筛选 Skill（exemplar 驱动）
│   └── 03-risk-check.md       # 风险排查 Skill（chain-of-thought 推理）
├── data/
│   ├── sample_kols.json       # 示例达人数据
│   └── schema.md              # 数据字段说明
├── exemplars/
│   ├── content_quality.json   # 内容质量评分案例
│   ├── interaction.json       # 互动真实度评分案例
│   ├── commercial_fit.json    # 商业适配度评分案例
│   ├── fan_profile.json       # 粉丝画像匹配评分案例
│   └── growth_trend.json      # 成长性评分案例
├── scraper/
│   ├── pugongying.py          # 蒲公英官网达人数据爬虫
│   └── requirements.txt
└── output/                    # Skill 输出结果（Git 忽略）
```

## 使用方式

### 1. 准备达人数据

项目自带示例数据 `data/sample_kols.json`，可直接使用。如需抓取最新数据：

```bash
cd scraper
pip install -r requirements.txt
python pugongying.py --output ../data/sample_kols.json
```

### 2. 在 Claude Code 中运行筛选

在项目根目录下打开 Claude Code，依次执行三个 Skill：

```
/01-hard-filter    # 第一步：硬筛选
/02-soft-score     # 第二步：软筛选打分（自动读取 exemplars/）
/03-risk-check     # 第三步：风险排查
```

每步输出写入 `output/` 目录，下一步自动读取上一步结果。

### 3. 查看结果

- `output/hard_filter_result.json` — 通过/淘汰/待确认列表，含逐项推理
- `output/soft_score_result.json` — 五维度打分 + 加权总分 + 推荐等级，含推理链
- `output/risk_check_result.json` — 安全/淘汰/待人工确认，含逐类风险推理

### 4. 迭代优化

运营确认推荐列表后，将误推（不该推的推了）和漏推（该推的没推）的案例，按格式添加到对应的 `exemplars/*.json` 文件中，下一轮筛选会自动更准。

## 效果

- 端到端筛选时间：6h → 30min（效率提升 75%+）
- 运营反馈：选出的达人跟我想的一致
