#!/usr/bin/env python3
"""
raw_data.json을 읽어서 market_status.json 업데이트용 분석 요약을 출력
Claude가 이 출력을 보고 market_status.json을 직접 업데이트함
"""

import json
from pathlib import Path

BASE_DIR = Path(__file__).parent
RAW_FILE = BASE_DIR / "raw_data.json"
STATUS_FILE = BASE_DIR / "market_status.json"


def main():
    if not RAW_FILE.exists():
        print("raw_data.json 없음. 먼저 update.py를 실행하세요.")
        return

    with open(RAW_FILE, encoding="utf-8") as f:
        raw = json.load(f)

    with open(STATUS_FILE, encoding="utf-8") as f:
        status = json.load(f)

    print(f"=== 크롤링 시각: {raw['crawled_at']} ===\n")
    print("아래 내용을 바탕으로 market_status.json의 각 셀을 업데이트해주세요.\n")
    print("셀 구성: 부동산/인프라/기업금융 × 선순위/메자닌/지분\n")
    print("각 셀에 입력할 항목:")
    print("  - grade: 호황 / 중립 / 위축")
    print("  - summary: 2~3문장 시황 요약")
    print("  - indicators.금리: 예상 금리 범위")
    print("  - indicators.LTV: 예상 LTV 범위 (해당 없으면 '-')")
    print("  - indicators.만기: 주요 만기 범위")
    print("  - notes: 특이사항\n")
    print("=" * 60)

    for section, items in raw["sections"].items():
        print(f"\n### {section} ###")
        for item in items:
            print(f"\n[{item['name']}] {'✓' if item['ok'] else '✗'}")
            if item["ok"]:
                # 텍스트에서 핵심만 출력 (처음 800자)
                lines = [l for l in item["text"].splitlines() if len(l) > 10]
                preview = "\n".join(lines[:20])
                print(preview[:800])
            else:
                print(item["text"])

    print("\n" + "=" * 60)
    print("\n현재 market_status.json 상태:")
    for key, cell in status["cells"].items():
        print(f"  {key}: grade={cell.get('grade', '-')}, updated={cell.get('updated', '-')}")


if __name__ == "__main__":
    main()
