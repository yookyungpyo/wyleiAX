"""TTS(음성 합성) 모듈.

pyttsx3를 사용하여 텍스트를 음성으로 출력합니다.
"""

import pyttsx3
import threading


class Speaker:
    """텍스트를 음성으로 변환하여 스피커로 출력하는 클래스."""

    def __init__(self, rate=170, volume=1.0):
        """
        Args:
            rate: 음성 속도 (단어/분).
            volume: 음성 볼륨 (0.0~1.0).
        """
        self.rate = rate
        self.volume = volume
        self._lock = threading.Lock()

    def _create_engine(self):
        """매 호출마다 새 엔진을 생성합니다 (스레드 안전)."""
        engine = pyttsx3.init()
        engine.setProperty("rate", self.rate)
        engine.setProperty("volume", self.volume)
        return engine

    def say(self, text):
        """텍스트를 음성으로 출력합니다.

        Args:
            text: 말할 텍스트 문자열.
        """
        with self._lock:
            engine = self._create_engine()
            print(f"[Jabis] 🔊 {text}")
            engine.say(text)
            engine.runAndWait()
            engine.stop()
