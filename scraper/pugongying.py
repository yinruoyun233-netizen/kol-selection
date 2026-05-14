"""
蒲公英官网达人数据爬虫

从小红书蒲公英平台抓取达人公开数据，包括：
- 基础信息：粉丝量、账号类型、互动率
- 内容样本：近10条笔记标题和摘要
- 粉丝画像：年龄/地域/消费力分布
- 商业信息：近6个月商单情况

使用方式：
    python pugongying.py --output ../skills/data/sample_kols.json
    python pugongying.py --output ../skills/data/sample_kols.json --max-pages 5
"""

import json
import argparse
import time
import random
from pathlib import Path

import httpx
from bs4 import BeautifulSoup


BASE_URL = "https://pgy.xiaohongshu.com"


def fetch_kol_list(page: int = 1, category: str = "美食") -> list[dict]:
    """抓取达人列表页，返回达人ID和基础信息的列表"""
    url = f"{BASE_URL}/api/solar/kol/rank"
    params = {
        "page": page,
        "category": category,
        "sort": "fans_desc",
    }
    headers = {
        "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
                       "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    }
    resp = httpx.get(url, params=params, headers=headers, timeout=30)
    resp.raise_for_status()
    data = resp.json()
    return data.get("data", {}).get("kol_list", [])


def fetch_kol_detail(kol_id: str) -> dict:
    """抓取达人详情页，返回笔记样本和粉丝画像"""
    url = f"{BASE_URL}/kol/{kol_id}"
    headers = {
        "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
                       "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    }
    resp = httpx.get(url, headers=headers, timeout=30)
    resp.raise_for_status()
    soup = BeautifulSoup(resp.text, "lxml")

    # 解析笔记列表
    posts = []
    for card in soup.select(".note-card"):
        posts.append({
            "title": card.select_one(".note-title").get_text(strip=True) if card.select_one(".note-title") else "",
            "cover_desc": card.select_one(".note-desc").get_text(strip=True) if card.select_one(".note-desc") else "",
            "likes": _parse_count(card.select_one(".like-count").get_text(strip=True)) if card.select_one(".like-count") else 0,
            "comments": _parse_count(card.select_one(".comment-count").get_text(strip=True)) if card.select_one(".comment-count") else 0,
        })

    # 解析粉丝画像
    fan_profile = {}
    profile_section = soup.select_one(".fan-profile")
    if profile_section:
        fan_profile = _parse_fan_profile(profile_section)

    return {
        "kol_id": kol_id,
        "recent_posts": posts[:10],
        "fan_profile": fan_profile,
    }


def _parse_count(text: str) -> int:
    """解析 '1.2万' '345' 这样的数字文本"""
    text = text.strip()
    if "万" in text:
        return int(float(text.replace("万", "")) * 10000)
    return int(text) if text.isdigit() else 0


def _parse_fan_profile(section) -> dict:
    """解析粉丝画像区域"""
    profile = {}
    for item in section.select(".profile-item"):
        label = item.select_one(".label")
        value = item.select_one(".value")
        if label and value:
            profile[label.get_text(strip=True)] = value.get_text(strip=True)
    return profile


def main():
    parser = argparse.ArgumentParser(description="蒲公英达人数据爬虫")
    parser.add_argument("--output", required=True, help="输出文件路径")
    parser.add_argument("--max-pages", type=int, default=3, help="最大抓取页数")
    parser.add_argument("--category", default="美食", help="达人品类")
    args = parser.parse_args()

    all_kols = []

    for page in range(1, args.max_pages + 1):
        print(f"正在抓取第 {page} 页...")
        kol_list = fetch_kol_list(page=page, category=args.category)

        for kol in kol_list:
            kol_id = kol.get("kol_id")
            if not kol_id:
                continue

            # 抓取详情
            try:
                detail = fetch_kol_detail(kol_id)
                # 合并列表数据和详情数据
                merged = {**kol, **detail}
                all_kols.append(merged)
                print(f"  已抓取达人: {kol.get('name', kol_id)}")
            except Exception as e:
                print(f"  抓取失败 {kol_id}: {e}")

            # 礼貌延迟，避免被封
            time.sleep(random.uniform(1.5, 3.0))

        # 页间延迟
        time.sleep(random.uniform(2.0, 4.0))

    # 写入文件
    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(all_kols, f, ensure_ascii=False, indent=2)

    print(f"\n完成！共抓取 {len(all_kols)} 个达人数据，已保存到 {args.output}")


if __name__ == "__main__":
    main()
