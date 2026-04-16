"""Jabis (Jarvis) 메인 모듈.

박수를 감지하면 인사하고 오늘의 스케줄을 음성으로 안내합니다.
"""

import os
import signal
import sys
import time
from datetime import datetime

from jabis.clap_detector import ClapDetector
from jabis.scheduler import Scheduler
from jabis.speaker import Speaker

BANNER = r"""
     ██╗ █████╗ ██████╗ ██╗███████╗
     ██║██╔══██╗██╔══██╗██║██╔════╝
     ██║███████║██████╔╝██║███████╗
██   ██║██╔══██║██╔══██╗██║╚════██║
╚█████╔╝██║  ██║██████╔╝██║███████║
 ╚════╝ ╚═╝  ╚═╝╚═════╝ ╚═╝╚══════╝
    Your Personal AI Assistant
"""

GREETINGS = {
    "morning": "좋은 아침입니다! 오늘도 상쾌한 하루가 되길 바랍니다.",
    "afternoon": "안녕하세요! 오후도 힘내세요.",
    "evening": "안녕하세요! 오늘 하루도 수고 많으셨습니다.",
    "night": "늦은 시간까지 고생하시네요. 무리하지 마세요.",
}


def _get_greeting():
    """현재 시간대에 맞는 인사말을 반환합니다."""
    hour = datetime.now().hour
    if 5 <= hour < 12:
        return GREETINGS["morning"]
    elif 12 <= hour < 17:
        return GREETINGS["afternoon"]
    elif 17 <= hour < 22:
        return GREETINGS["evening"]
    else:
        return GREETINGS["night"]


class Jabis:
    """박수 감지 → 인사 → 스케줄 안내를 수행하는 메인 클래스."""

    def __init__(self, schedule_path=None, threshold=0.4, auto_calibrate=False):
        """
        Args:
            schedule_path: 스케줄 JSON 파일 경로. None이면 기본 경로 사용.
            threshold: 박수 감지 임계값.
            auto_calibrate: True면 시작 시 주변 소음 기반 자동 보정.
        """
        if schedule_path is None:
            base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            schedule_path = os.path.join(base_dir, "config", "schedule.json")

        self.speaker = Speaker(rate=170, volume=1.0)
        self.scheduler = Scheduler(schedule_path)
        self.detector = ClapDetector(threshold=threshold)
        self.auto_calibrate = auto_calibrate

    def _on_clap(self):
        """박수 감지 시 실행되는 콜백."""
        print("\n[Jabis] 👏 박수가 감지되었습니다!")

        greeting = _get_greeting()
        schedule_text = self.scheduler.format_schedule_text()

        full_text = f"{greeting} {schedule_text}"
        self.speaker.say(full_text)

        print("[Jabis] 다시 박수를 기다리는 중...\n")

    def run(self):
        """Jabis를 시작합니다. Ctrl+C로 종료할 수 있습니다."""
        print(BANNER)
        print("[Jabis] 시스템을 시작합니다...")

        if self.auto_calibrate:
            self.detector.calibrate(duration=3)

        self.detector.on_clap(self._on_clap)
        self.detector.start()

        print(f"[Jabis] 박수 감지 임계값: {self.detector.threshold:.4f}")
        print("[Jabis] 마이크 대기 중... 박수를 치면 인사와 함께 오늘 스케줄을 알려드립니다!")
        print("[Jabis] 종료하려면 Ctrl+C를 누르세요.\n")

        # 메인 스레드를 살려두면서 시그널 처리
        def _shutdown(sig, frame):
            print("\n[Jabis] 종료합니다. 좋은 하루 되세요!")
            self.detector.stop()
            sys.exit(0)

        signal.signal(signal.SIGINT, _shutdown)
        signal.signal(signal.SIGTERM, _shutdown)

        try:
            while True:
                time.sleep(0.5)
        except KeyboardInterrupt:
            _shutdown(None, None)
