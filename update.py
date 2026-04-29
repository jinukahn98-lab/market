#!/usr/bin/env python3
"""
시황 크롤러 - "업데이트해줘" 시 Claude가 실행
크롤링한 원본 텍스트를 raw_data.json에 저장
이후 Claude가 raw_data.json을 분석해 market_status.json 업데이트
"""

import json
import time
import random
from datetime import datetime
from pathlib import Path

try:
    import requests
    from bs4 import BeautifulSoup
except ImportError:
    print("필요 패키지 설치 중...")
    import subprocess
    subprocess.run(["pip", "install", "requests", "beautifulsoup4", "lxml", "-q"])
    import requests
    from bs4 import BeautifulSoup

BASE_DIR = Path(__file__).parent
SOURCES_FILE = BASE_DIR / "sources.json"
OUTPUT_FILE = BASE_DIR / "raw_data.json"

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/124.0.0.0 Safari/537.36"
    ),
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "ko-KR,ko;q=0.9,en-US;q=0.8",
    "Accept-Encoding": "gzip, deflate, br",
    "Connection": "keep-alive",
    "Upgrade-Insecure-Requests": "1",
}


def fetch(url: str, selector: str = "body", timeout: int = 12) -> str:
    try:
        session = requests.Session()
        session.headers.update(HEADERS)
        # 첫 요청으로 쿠키 획득
        domain = "/".join(url.split("/")[:3])
        try:
            session.get(domain, timeout=6)
            time.sleep(random.uniform(0.5, 1.2))
        except Exception:
            pass

        resp = session.get(url, timeout=timeout)
        resp.raise_for_status()
        resp.encoding = resp.apparent_encoding

        soup = BeautifulSoup(resp.text, "lxml")

        # 불필요한 태그 제거
        for tag in soup(["script", "style", "nav", "footer", "header", "iframe", "noscript"]):
            tag.decompose()

        target = soup.select_one(selector) if selector != "body" else soup.body
        if target is None:
            target = soup.body

        text = target.get_text(separator="\n", strip=True) if target else ""
        # 연속 빈 줄 정리, 최대 3000자
        lines = [l for l in text.splitlines() if l.strip()]
        return "\n".join(lines)[:3000]

    except requests.HTTPError as e:
        return f"[HTTP {e.response.status_code}] {url}"
    except Exception as e:
        return f"[오류] {str(e)[:100]}"


def crawl_all() -> dict:
    with open(SOURCES_FILE, encoding="utf-8") as f:
        sources = json.load(f)

    results = {
        "crawled_at": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "sections": {}
    }

    for section, items in sources.items():
        print(f"\n[{section}] 크롤링 중...")
        results["sections"][section] = []
        for item in items:
            print(f"  → {item['name']} ...", end=" ", flush=True)
            text = fetch(item["url"], item.get("selector", "body"))
            ok = not text.startswith("[")
            print("OK" if ok else text[:60])
            results["sections"][section].append({
                "name": item["name"],
                "url": item["url"],
                "text": text,
                "ok": ok
            })
            time.sleep(random.uniform(0.8, 1.8))

    return results


if __name__ == "__main__":
    print("=== 시황 크롤링 시작 ===")
    data = crawl_all()

    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

    ok_count = sum(
        1 for sec in data["sections"].values()
        for item in sec if item["ok"]
    )
    total = sum(len(v) for v in data["sections"].values())
    print(f"\n완료: {ok_count}/{total} 소스 수집 성공")
    print(f"저장: {OUTPUT_FILE}")
    print("\nClaude에게 분석을 요청하세요: '방금 크롤링한 데이터로 시황 업데이트해줘'")
