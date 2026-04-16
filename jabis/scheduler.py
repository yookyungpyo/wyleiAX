"""스케줄 관리 모듈.

JSON 파일에서 요일별/날짜별 스케줄을 읽고 오늘의 일정을 제공합니다.
"""

import json
import os
from datetime import datetime

DAY_NAMES_KR = {
    "Monday": "월요일",
    "Tuesday": "화요일",
    "Wednesday": "수요일",
    "Thursday": "목요일",
    "Friday": "금요일",
    "Saturday": "토요일",
    "Sunday": "일요일",
}


class Scheduler:
    """JSON 기반 스케줄 관리 클래스."""

    def __init__(self, schedule_path):
        """
        Args:
            schedule_path: 스케줄 JSON 파일 경로.
        """
        self.schedule_path = schedule_path
        self._ensure_schedule_file()

    def _ensure_schedule_file(self):
        """스케줄 파일이 없으면 샘플 파일을 생성합니다."""
        if not os.path.exists(self.schedule_path):
            sample = {
                "_설명": "요일별 반복 일정은 'weekly'에, 특정 날짜 일정은 'dates'에 작성하세요.",
                "weekly": {
                    "Monday": [
                        {"time": "09:00", "task": "주간 회의"},
                        {"time": "14:00", "task": "프로젝트 리뷰"},
                    ],
                    "Tuesday": [
                        {"time": "10:00", "task": "코드 리뷰"},
                    ],
                    "Wednesday": [
                        {"time": "09:30", "task": "스탠드업 미팅"},
                        {"time": "15:00", "task": "스터디"},
                    ],
                    "Thursday": [
                        {"time": "11:00", "task": "1:1 미팅"},
                    ],
                    "Friday": [
                        {"time": "09:00", "task": "주간 회고"},
                        {"time": "17:00", "task": "퇴근 전 정리"},
                    ],
                    "Saturday": [],
                    "Sunday": [],
                },
                "dates": {
                    "2026-04-20": [
                        {"time": "12:00", "task": "생일 파티"},
                    ],
                },
            }
            os.makedirs(os.path.dirname(self.schedule_path), exist_ok=True)
            with open(self.schedule_path, "w", encoding="utf-8") as f:
                json.dump(sample, f, ensure_ascii=False, indent=2)

    def _load(self):
        """JSON 파일을 읽어 반환합니다."""
        with open(self.schedule_path, "r", encoding="utf-8") as f:
            return json.load(f)

    def get_today_schedule(self):
        """오늘의 스케줄 목록을 반환합니다.

        날짜별 일정이 있으면 우선, 없으면 요일별 반복 일정을 반환합니다.

        Returns:
            list[dict]: [{"time": "09:00", "task": "..."}] 형태의 리스트.
        """
        data = self._load()
        today_str = datetime.now().strftime("%Y-%m-%d")
        day_name = datetime.now().strftime("%A")

        # 특정 날짜 일정 우선
        date_schedule = data.get("dates", {}).get(today_str, [])
        weekly_schedule = data.get("weekly", {}).get(day_name, [])

        combined = date_schedule + weekly_schedule
        combined.sort(key=lambda x: x.get("time", "00:00"))
        return combined

    def format_schedule_text(self):
        """오늘의 스케줄을 음성 출력용 텍스트로 변환합니다.

        Returns:
            str: 스케줄 안내 텍스트.
        """
        now = datetime.now()
        day_kr = DAY_NAMES_KR.get(now.strftime("%A"), now.strftime("%A"))
        date_str = now.strftime(f"%m월 %d일 {day_kr}")

        schedules = self.get_today_schedule()

        if not schedules:
            return f"오늘은 {date_str}입니다. 등록된 일정이 없습니다. 자유로운 하루 보내세요!"

        lines = [f"오늘은 {date_str}입니다. 오늘의 일정을 알려드리겠습니다."]
        for i, item in enumerate(schedules, 1):
            time_str = item.get("time", "")
            task = item.get("task", "")
            lines.append(f"{i}번. {time_str}에 {task}.")

        lines.append(f"총 {len(schedules)}개의 일정이 있습니다. 오늘도 화이팅하세요!")
        return " ".join(lines)
