# 🎮 百家号推流工具集 (Baijiahao Traffic Tools)

> 专为**游戏类**百家号创作者设计的开源推流工具集  
> 帮助你更高效地优化标题、生成分享文案、构建追踪链接，把百家号内容推到更多平台。

**仓库地址**：https://github.com/shiliuliu311/baijiahao-tuiliu-tools  
**百家号后台**：https://baijiahao.baidu.com/builder/rc/home

> 本项目可与之前的 **game-news-pipeline** 配合使用：先用 pipeline 生产/发布游戏新闻，再用本工具做标题优化 + 多平台推流。

---

## 🚀 工具列表

| 工具 | 说明 | 路径 |
|------|------|------|
| **标题优化器** | 针对游戏内容生成高点击标题 + SEO 关键词建议 | `tools/title_optimizer.py` |
| **分享文案生成器** | 一键生成小红书 / 知乎 / 微博 / X(推特) / QQ群 推广文案 | `tools/share_generator.py` |
| **UTM 追踪链接构建** | 为百家号文章生成带来源追踪的分享链接 | `tools/utm_builder.py` |
| **游戏 SEO 关键词库** | 常用游戏类长尾词与热点模板 | `data/game_keywords.md` |
| **平台分享模板** | 可直接复制使用的 Markdown 模板 | `templates/` |
| **推流检查清单** | 发布前/后的推流步骤清单 | `tips/promotion_checklist.md` |

---

## 📦 快速开始

### 1. 克隆仓库

```bash
git clone https://github.com/shiliuliu311/baijiahao-tuiliu-tools.git
cd baijiahao-tuiliu-tools
```

### 2. 安装依赖（可选，仅 Python 脚本需要）

```bash
pip install -r requirements.txt
```

### 3. 使用示例

#### 生成游戏类高点击标题

```bash
python tools/title_optimizer.py --topic "原神新角色" --style hot
```

#### 生成多平台分享文案

```bash
python tools/share_generator.py \
  --title "这款游戏更新后，玩家直呼：太强了！" \
  --url "https://baijiahao.baidu.com/s?id=xxxxxx" \
  --platform all
```

#### 构建 UTM 追踪链接

```bash
python tools/utm_builder.py \
  --url "https://baijiahao.baidu.com/s?id=xxxxxx" \
  --source xiaohongshu \
  --campaign game_update_2026
```

---

## 💡 推流核心策略（游戏类专属）

1. **标题为王**  
   游戏类内容标题要带情绪词 + 数字 + 痛点（例：「更新后直呼太强」、「3分钟理清」、「老玩家都惊呆」）。

2. **多平台分发**  
   百家号文章发布后，立即用本工具生成小红书、知乎、微博、QQ群、游戏社区的分享文案，形成流量闭环。

3. **搜索引擎优化**  
   百度搜索是百家号最大流量来源。标题和正文前 300 字必须包含核心关键词（游戏名 + “攻略”/“更新”/“玩法”）。

4. **原创声明**  
   发布时勾选「声明原创」，可获得更高流量分成。

5. **发布时间**  
   游戏用户活跃高峰：中午12:00-14:00、晚上19:00-22:00、周末全天。

---

## 📂 目录结构

```
baijiahao-tuiliu-tools/
├── README.md
├── requirements.txt
├── tools/
│   ├── title_optimizer.py
│   ├── share_generator.py
│   └── utm_builder.py
├── templates/
│   ├── xiaohongshu.md
│   ├── zhihu.md
│   ├── weibo.md
│   └── x_twitter.md
├── data/
│   └── game_keywords.md
└── tips/
    └── promotion_checklist.md
```

---

## ⚠️ 免责声明

- 本工具仅供学习与个人推广使用，请遵守各平台规则。
- 不建议使用任何自动化脚本进行批量注册、刷量、违规导流等行为。
- 使用本工具产生的任何后果，作者不承担责任。

---

## 🌟 贡献

欢迎提 Issue 和 PR！如果你有更好的游戏类标题公式、关键词库或推广策略，请提交 PR。

---

**Made for 游戏百家号创作者** · 2026
