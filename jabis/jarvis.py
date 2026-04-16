"""Jabis (Jarvis) 메인 모듈.

박수를 감지하면 인사하고 오늘의 스케줄을 음성으로 안내한 뒤,
음성 대화 모드로 진입하여 자유롭게 대화할 수 있습니다.
"""

import os
import signal
import sys
import time
from datetime import datetime

from jabis.chatbot import Chatbot
from jabis.clap_detector import ClapDetector
from jabis.listener import Listener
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

EXIT_KEYWORDS = {"종료", "끝", "그만", "잘가", "잘 가", "바이바이", "bye", "exit", "quit"}
MAX_SILENCE_COUNT = 2  # 연속 무응답 횟수 초과 시 대화 종료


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
    """박수 감지 → 인사 → 스케줄 안내 → 음성 대화를 수행하는 메인 클래스."""

    def __init__(
        self,
        schedule_path=None,
        threshold=0.4,
        auto_calibrate=False,
        api_key=None,
        model="gpt-4o-mini",
    ):
        """
        Args:
            schedule_path: 스케줄 JSON 파일 경로. None이면 기본 경로 사용.
            threshold: 박수 감지 임계값.
            auto_calibrate: True면 시작 시 주변 소음 기반 자동 보정.
            api_key: OpenAI API 키. None이면 환경변수 OPENAI_API_KEY 사용.
            model: OpenAI 모델 이름.
        """
        if schedule_path is None:
            base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            schedule_path = os.path.join(base_dir, "config", "schedule.json")

        self.speaker = Speaker(rate=170, volume=1.0)
        self.scheduler = Scheduler(schedule_path)
        self.detector = ClapDetector(threshold=threshold)
        self.listener = Listener(language="ko-KR")
        self.auto_calibrate = auto_calibrate

        self.chatbot = None
        self._api_key = api_key
        self._model = model
        self._in_conversation = False

    def _init_chatbot(self):
        """Chatbot을 초기화합니다. API 키가 없으면 대화 기능을 비활성화합니다."""
        try:
            self.chatbot = Chatbot(api_key=self._api_key, model=self._model)
            return True
        except ValueError as e:
            print(f"[Jabis] ⚠️ {e}")
            print("[Jabis] 대화 기능이 비활성화됩니다. 인사와 스케줄 안내만 동작합니다.")
            self.chatbot = None
            return False

    def _run_conversation(self):
        """음성 대화 루프를 실행합니다."""
        if not self.chatbot:
            return

        # 스케줄 정보를 포함한 새 세션 시작
        schedule_text = self.scheduler.format_schedule_text()
        self.chatbot.start_session(schedule_text=schedule_text)

        self.speaker.say("무엇을 도와드릴까요? 종료라고 말하면 대화를 끝냅니다.")

        silence_count = 0

        while True:
            user_text = self.listener.listen()

            if user_text is None:
                silence_count += 1
                if silence_count >= MAX_SILENCE_COUNT:
                    self.speaker.say(
                        "말씀이 없으시네요. 대화를 종료합니다. "
                        "다시 박수를 치면 불러주세요!"
                    )
                    break
                self.speaker.say("잘 못 들었습니다. 다시 말씀해주세요.")
                continue

            silence_count = 0

            # 종료 키워드 확인
            if user_text.strip() in EXIT_KEYWORDS:
                self.speaker.say("알겠습니다. 필요하면 언제든 박수를 쳐주세요!")
                break

            # AI 응답 생성 및 출력
            reply = self.chatbot.chat(user_text)
            self.speaker.say(reply)

    def _on_clap(self):
        """박수 감지 시 실행되는 콜백."""
        if self._in_conversation:
            return

        self._in_conversation = True

        # 대화 중에는 박수 감지를 일시 중지
        self.detector.stop()

        print("\n[Jabis] 👏 박수가 감지되었습니다!")

        # 인사 + 스케줄 안내
        greeting = _get_greeting()
        schedule_text = self.scheduler.format_schedule_text()
        self.speaker.say(f"{greeting} {schedule_text}")

        # 대화 모드 진입
        self._run_conversation()

        # 대화 종료 후 박수 감지 재개
        print("[Jabis] 다시 박수를 기다리는 중...\n")
        self.detector.start()
        self._in_conversation = False

    def run(self):
        """Jabis를 시작합니다. Ctrl+C로 종료할 수 있습니다."""
        print(BANNER)
        print("[Jabis] 시스템을 시작합니다...")

        has_chat = self._init_chatbot()

        if self.auto_calibrate:
            self.detector.calibrate(duration=3)

        self.detector.on_clap(self._on_clap)
        self.detector.start()

        print(f"[Jabis] 박수 감지 임계값: {self.detector.threshold:.4f}")
        if has_chat:
            print("[Jabis] 대화 기능: 활성화 ✓")
        else:
            print("[Jabis] 대화 기능: 비활성화 (API 키 없음)")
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
