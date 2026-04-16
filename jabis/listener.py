"""음성 인식(STT) 모듈.

SpeechRecognition 라이브러리를 사용하여 마이크 입력을 텍스트로 변환합니다.
"""

import speech_recognition as sr


class Listener:
    """마이크 음성을 텍스트로 변환하는 클래스."""

    def __init__(self, language="ko-KR", timeout=5, phrase_time_limit=10):
        """
        Args:
            language: 음성 인식 언어 코드.
            timeout: 음성 입력 대기 최대 시간(초). 이 시간 내에 말을 시작해야 함.
            phrase_time_limit: 한 번의 발화 최대 시간(초).
        """
        self.language = language
        self.timeout = timeout
        self.phrase_time_limit = phrase_time_limit
        self.recognizer = sr.Recognizer()
        self.recognizer.dynamic_energy_threshold = True

    def listen(self):
        """마이크에서 음성을 듣고 텍스트로 변환합니다.

        Returns:
            str | None: 인식된 텍스트. 실패 시 None.
        """
        try:
            with sr.Microphone() as source:
                print("[Jabis] 🎤 듣고 있습니다...")
                self.recognizer.adjust_for_ambient_noise(source, duration=0.3)
                audio = self.recognizer.listen(
                    source,
                    timeout=self.timeout,
                    phrase_time_limit=self.phrase_time_limit,
                )

            print("[Jabis] 음성을 분석하는 중...")
            text = self.recognizer.recognize_google(audio, language=self.language)
            print(f"[Jabis] 📝 인식: \"{text}\"")
            return text

        except sr.WaitTimeoutError:
            print("[Jabis] 음성이 감지되지 않았습니다.")
            return None
        except sr.UnknownValueError:
            print("[Jabis] 음성을 이해하지 못했습니다.")
            return None
        except sr.RequestError as e:
            print(f"[Jabis] 음성 인식 서비스 오류: {e}")
            return None
