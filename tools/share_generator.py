#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
多平台分享文案生成器
一键生成适合小红书、知乎、微博、X、QQ群等平台的推广文案
"""

import argparse

def generate_xiaohongshu(title: str, url: str) -> str:
    return f"""🎮 {title}

刚在百家号看到这篇，真的太有料了！
游戏玩家必看～

👉 {url}

#游戏 #游戏攻略 #游戏更新 #百家号
""".strip()

def generate_zhihu(title: str, url: str) -> str:
    return f"""【游戏资讯】{title}

最近在百家号写了一篇关于这个话题的详细解析，分享给大家。

正文链接：{url}

欢迎讨论和补充~
""".strip()

def generate_weibo(title: str, url: str) -> str:
    return f"""🎮 {title}

详情点这里：{url}

#游戏 #游戏新闻
""".strip()

def generate_x(title: str, url: str) -> str:
    return f"""🎮 {title}

{url}

#Game #Gaming
""".strip()

def generate_qq(title: str, url: str) -> str:
    return f"""【游戏推荐】{title}

看完直呼好用！
链接：{url}
""".strip()

def main():
    parser = argparse.ArgumentParser(description="多平台分享文案生成器")
    parser.add_argument("--title", required=True, help="文章标题")
    parser.add_argument("--url", required=True, help="百家号文章链接")
    parser.add_argument("--platform", default="all",
                        choices=["all", "xiaohongshu", "zhihu", "weibo", "x", "qq"],
                        help="目标平台")
    args = parser.parse_args()

    generators = {
        "xiaohongshu": ("小红书", generate_xiaohongshu),
        "zhihu": ("知乎", generate_zhihu),
        "weibo": ("微博", generate_weibo),
        "x": ("X / Twitter", generate_x),
        "qq": ("QQ群 / 私聊", generate_qq),
    }

    platforms = generators.keys() if args.platform == "all" else [args.platform]

    print("\n" + "=" * 60)
    for p in platforms:
        name, func = generators[p]
        print(f"\n📝 【{name}】")
        print("-" * 40)
        print(func(args.title, args.url))
    print("\n" + "=" * 60)
    print("\n提示：直接复制对应平台文案即可发布。")

if __name__ == "__main__":
    main()
