# KOL Selection — 达人筛选 AI 工作流

基于 Claude Skill 的达人（KOL）智能筛选系统。从供应商提报的几百个达人中，通过三层筛选工作流（硬筛选 → 软筛选 → 风险排查），高效筛选出合适的合作对象。

## 工作流

```
蒲公英爬虫抓取达人数据
        │
        ▼
  /01-hard-filter ──→ 淘汰不合格达人（粉丝量/活跃度/品类/互动率）
        │
        ▼
  /02-soft-score ──→ 五维度打分（内容质量/互动真实度/商业适配度/粉丝画像/成长性）
        │
        ▼
  /03-risk-check ──→ 一票否决（合作风险/公关风险/数据造假/合规风险）
        │
        ▼
   输出推荐列表（JSON） ──→ 运营确认 ──→ 反馈回喂
```

## 项目结构

```
kol-selection/
├── .claude/skills/
│   ├── 01-hard-filter.md      # 硬筛选 Skill（/01-hard-filter 调用）
│   ├── 02-soft-score.md       # 软筛选 Skill（/02-soft-score 调用）
│   └── 03-risk-check.md      # 风险排查 Skill（/03-risk-check 调用）
├── data/
│   ├── sample_kols.json       # 示例达人数据
│   └── schema.md              # 数据字段说明
├── exemplars/
│   ├── content_quality.json   # 内容质量评分案例
│   ├── interaction.json       # 互动真实度评分案例
│   └── commercial_fit.json    # 商业适配度评分案例
├── scraper/
│   ├── pugongying.py          # 蒲公英官网达人数据爬虫
│   └── requirements.txt
└── output/                    # Skill 输出结果
```

## 使用方式

### 1. 克隆项目

```bash
git clone https://github.com/yinruoyun233-netizen/kol-selection.git
cd kol-selection
```

### 2. 抓取达人数据（可选）

项目自带示例数据 `data/sample_kols.json`，可以直接使用。如需抓取最新数据：

```bash
cd scraper
pip install -r requirements.txt
python pugongying.py --output ../data/sample_kols.json
```

### 3. 在 Claude Code 中运行筛选

在这个项目目录下打开 Claude Code，依次执行三个 Skill：

```
/01-hard-filter    # 第一步：硬筛选
/02-soft-score     # 第二步：软筛选打分
/03-risk-check     # 第三步：风险排查
```

每步的输出写入 `output/` 目录，下一步会自动读取上一步的结果。

### 4. 查看结果

- `output/hard_filter_result.json` — 硬筛选通过/淘汰/待确认
- `output/soft_score_result.json` — 五维度打分 + 推荐等级
- `output/risk_check_result.json` — 风险排查结果（安全/不安全/待确认）

### 5. 运营确认 & 反馈

运营确认推荐列表后，将采纳/误推/漏推的案例更新到 `exemplars/` 目录，下一轮筛选会更准。

## 效果

- 端到端筛选时间：2h → 30min（效率提升 75%）
- 采纳率目标：> 60%
- 漏推率目标：< 5%
