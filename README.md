# KOL Selection — 达人筛选 AI 工作流

基于 Claude Skill 的达人（KOL）智能筛选系统。从供应商提报的几百个达人中，通过三层筛选工作流（硬筛选 → 软筛选 → 风险排查），高效筛选出合适的合作对象。

## 工作流

```
蒲公英爬虫抓取达人数据
        │
        ▼
   硬筛选 Skill ──→ 淘汰不合格达人（粉丝量/活跃度/品类/互动率）
        │
        ▼
   软筛选 Skill ──→ 五维度打分（内容质量/互动真实度/商业适配度/粉丝画像/成长性）
        │
        ▼
  风险排查 Skill ──→ 一票否决（合作风险/公关风险/数据造假/合规风险）
        │
        ▼
   输出推荐列表（JSON） ──→ 运营确认 ──→ 反馈回喂
```

## 项目结构

```
kol-selection/
├── README.md
├── scraper/
│   ├── pugongying.py          # 蒲公英官网达人数据爬虫
│   └── requirements.txt       # 爬虫依赖
├── skills/
│   ├── 01-hard-filter.md      # 硬筛选 Skill
│   ├── 02-soft-score.md       # 软筛选 Skill
│   ├── 03-risk-check.md       # 风险排查 Skill
│   ├── data/
│   │   ├── sample_kols.json   # 示例达人数据
│   │   └── schema.md          # 数据字段说明
│   └── exemplars/
│       ├── content_quality.json    # 内容质量评分案例
│       ├── interaction.json        # 互动真实度评分案例
│       └── commercial_fit.json     # 商业适配度评分案例
└── output/
    └── .gitkeep
```

## 使用方式

### 1. 抓取达人数据

```bash
cd scraper
pip install -r requirements.txt
python pugongying.py --output ../skills/data/sample_kols.json
```

### 2. 在 Claude Code 中运行筛选

```bash
# 硬筛选：淘汰不符合硬性标准的达人
/01-hard-filter

# 软筛选：对通过的达人五维度打分
/02-soft-score

# 风险排查：一票否决检查
/03-risk-check
```

### 3. 运营确认 & 反馈

输出 JSON 推荐列表 → 运营确认采纳/拒绝/漏推 → 更新 exemplar 池 → 下一轮筛选更准

## 效果

- 端到端筛选时间：2h → 30min（效率提升 75%）
- 采纳率目标：> 60%
- 漏推率目标：< 5%
