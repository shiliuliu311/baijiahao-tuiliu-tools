#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
UTM 追踪链接构建器
为百家号文章生成带来源参数的分享链接，方便后续分析流量来源
"""

import argparse
from urllib.parse import urlparse, parse_qs, urlencode, urlunparse

def build_utm_url(base_url: str, source: str, medium: str = "social",
                  campaign: str = "baijiahao_tuiliu", content: str = "") -> str:
    parsed = urlparse(base_url)
    query = parse_qs(parsed.query)

    query["utm_source"] = [source]
    query["utm_medium"] = [medium]
    query["utm_campaign"] = [campaign]
    if content:
        query["utm_content"] = [content]

    new_query = urlencode(query, doseq=True)
    return urlunparse((
        parsed.scheme,
        parsed.netloc,
        parsed.path,
        parsed.params,
        new_query,
        parsed.fragment
    ))

def main():
    parser = argparse.ArgumentParser(description="UTM 追踪链接构建器")
    parser.add_argument("--url", required=True, help="原始百家号文章链接")
    parser.add_argument("--source", required=True,
                        help="来源平台，例如：xiaohongshu / weibo / zhihu / qq / x")
    parser.add_argument("--medium", default="social", help="媒介类型，默认 social")
    parser.add_argument("--campaign", default="baijiahao_tuiliu", help="活动名称")
    parser.add_argument("--content", default="", help="内容标识（可选）")
    args = parser.parse_args()

    result = build_utm_url(args.url, args.source, args.medium, args.campaign, args.content)
    print("\n🔗 带 UTM 参数的分享链接：\n")
    print(result)
    print("\n可直接复制到小红书、微博、知乎等平台使用。")
    print("注意：百家号本身不支持 UTM 统计，但可用于自建短链/跳转页追踪。")

if __name__ == "__main__":
    main()
