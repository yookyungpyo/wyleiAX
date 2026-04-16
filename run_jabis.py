#!/usr/bin/env python3
"""Jabis 실행 스크립트.

사용법:
    python run_jabis.py                          # 기본 실행
    python run_jabis.py --calibrate              # 주변 소음 자동 보정 후 실행
    python run_jabis.py --threshold 0.3          # 감지 임계값 직접 지정
    python run_jabis.py --api-key sk-xxxx        # OpenAI API 키 지정 (대화 기능)
"""

import argparse
import sys
import os

# 프로젝트 루트를 sys.path에 추가
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from jabis.jarvis import Jabis


def main():
    parser = argparse.ArgumentParser(
        description="Jabis - 박수를 치면 인사하고 하루 스케줄을 알려주는 AI 비서"
    )
    parser.add_argument(
        "--calibrate",
        action="store_true",
        help="시작 시 주변 소음을 측정하여 감지 임계값을 자동 설정합니다.",
    )
    parser.add_argument(
        "--threshold",
        type=float,
        default=0.4,
        help="박수 감지 임계값 (0.0~1.0, 기본값: 0.4). 작을수록 민감합니다.",
    )
    parser.add_argument(
        "--schedule",
        type=str,
        default=None,
        help="스케줄 JSON 파일 경로 (기본값: config/schedule.json)",
    )
    parser.add_argument(
        "--api-key",
        type=str,
        default=None,
        help="OpenAI API 키. 미지정 시 환경변수 OPENAI_API_KEY를 사용합니다.",
    )
    parser.add_argument(
        "--model",
        type=str,
        default="gpt-4o-mini",
        help="OpenAI 모델 (기본값: gpt-4o-mini)",
    )

    args = parser.parse_args()

    jabis = Jabis(
        schedule_path=args.schedule,
        threshold=args.threshold,
        auto_calibrate=args.calibrate,
        api_key=args.api_key,
        model=args.model,
    )
    jabis.run()


if __name__ == "__main__":
    main()
