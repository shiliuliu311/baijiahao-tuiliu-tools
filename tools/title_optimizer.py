#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
游戏类百家号标题优化器
生成高点击、适合百度搜索的标题
"""

import argparse
import random

# 游戏类高点击标题模板
HOT_TEMPLATES = [
    "{话题}：玩家直呼太强了！",
    "{话题}，3分钟让你理清全部变化",
    "{话题}！老玩家看完都惊呆",
    "刚更新的{话题}，这波操作直接破防",
    "{话题}全解析：从入门到高手就看这一篇",
    "{话题}！官方没说的隐藏玩法",
    "{话题}，玩家：这波更新真的香",
    "{话题}：一张图看懂全部变化",
    "{话题}，这个详情太精了",
    "{话题}！建议全体玩家立即体验",
]

SEO_TEMPLATES = [
    "{话题}攻略指南：最新玩法一览",
    "{话题}更新内容详解（{year}最新）",
    "{话题}完整攻略：从新手到高手",
    "{话题}玩法总结：这几点必看",
    "{话题}最新资讯与解析",
    "{话题}全面解析：你需要知道的一切",
]

EMOTION_WORDS = ["太强了", "直呼", "惊呆", "香到爆", "必看", "神操", "破防", "一键"]

def generate_titles(topic: str, style: str = "hot", count: int = 8) -> list[str]:
    year = "2026"
    templates = HOT_TEMPLATES if style == "hot" else SEO_TEMPLATES
    results = []
    for _ in range(count):
        tpl = random.choice(templates)
        title = tpl.format(话题=topic, year=year)
        # 确保标题长度合理（百家号建议 20-35 字）
        if 12 <= len(title) <= 40:
            results.append(title)
    # 去重
    return list(dict.fromkeys(results))[:count]

def main():
    parser = argparse.ArgumentParser(description="游戏类百家号标题优化器")
    parser.add_argument("--topic", required=True, help="核心话题，例如：原神新角色")
    parser.add_argument("--style", choices=["hot", "seo"], default="hot", help="标题风格：hot=高点击, seo=搜索优化")
    parser.add_argument("--count", type=int, default=8, help="生成数量")
    args = parser.parse_args()

    titles = generate_titles(args.topic, args.style, args.count)
    print(f"\n🎮 话题：{args.topic}  |  风格：{args.style}\n")
    print("=" * 50)
    for i, t in enumerate(titles, 1):
        print(f"{i:2d}. {t}")
    print("=" * 50)
    print("\n提示：选择后可直接复制到百家号标题栏，建议勾选「声明原创」。")

if __name__ == "__main__":
    main()
