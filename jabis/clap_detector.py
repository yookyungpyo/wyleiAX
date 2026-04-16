"""박수 소리 감지 모듈.

마이크로부터 실시간 오디오를 캡처하여 박수 소리(짧고 큰 충격음)를 감지합니다.
"""

import numpy as np
import sounddevice as sd
import time
import threading


class ClapDetector:
    """마이크 입력에서 박수 소리를 감지하는 클래스."""

    def __init__(
        self,
        threshold=0.4,
        cooldown=1.0,
        sample_rate=44100,
        block_size=1024,
    ):
        """
        Args:
            threshold: 박수로 인식할 최소 음량 (0.0~1.0). 환경에 따라 조절.
            cooldown: 박수 감지 후 다음 감지까지 대기 시간(초).
            sample_rate: 오디오 샘플링 레이트(Hz).
            block_size: 한 번에 처리할 오디오 프레임 수.
        """
        self.threshold = threshold
        self.cooldown = cooldown
        self.sample_rate = sample_rate
        self.block_size = block_size

        self._last_clap_time = 0.0
        self._running = False
        self._stream = None
        self._callback = None
        self._lock = threading.Lock()

    def on_clap(self, callback):
        """박수 감지 시 호출할 콜백 함수를 등록합니다.

        Args:
            callback: 인자 없는 callable.
        """
        self._callback = callback

    def _audio_callback(self, indata, frames, time_info, status):
        """sounddevice 스트림 콜백 — 매 블록마다 호출됩니다."""
        if status:
            return

        # RMS(Root Mean Square) 음량 계산
        amplitude = np.sqrt(np.mean(indata ** 2))

        if amplitude > self.threshold:
            now = time.time()
            with self._lock:
                if now - self._last_clap_time > self.cooldown:
                    self._last_clap_time = now
                    if self._callback:
                        # 메인 스레드 블로킹 방지를 위해 별도 스레드로 실행
                        threading.Thread(
                            target=self._callback, daemon=True
                        ).start()

    def start(self):
        """마이크 스트림을 열고 박수 감지를 시작합니다."""
        if self._running:
            return

        self._running = True
        self._stream = sd.InputStream(
            samplerate=self.sample_rate,
            blocksize=self.block_size,
            channels=1,
            dtype="float32",
            callback=self._audio_callback,
        )
        self._stream.start()

    def stop(self):
        """박수 감지를 중지하고 마이크 스트림을 닫습니다."""
        self._running = False
        if self._stream:
            self._stream.stop()
            self._stream.close()
            self._stream = None

    def calibrate(self, duration=3):
        """주변 소음을 측정하여 threshold를 자동 설정합니다.

        Args:
            duration: 측정 시간(초).

        Returns:
            설정된 threshold 값.
        """
        print(f"[Jabis] 주변 소음을 {duration}초간 측정합니다. 조용히 해주세요...")
        recording = sd.rec(
            int(duration * self.sample_rate),
            samplerate=self.sample_rate,
            channels=1,
            dtype="float32",
        )
        sd.wait()

        # 주변 소음의 최대 RMS 기준 3배를 threshold로 설정
        block_count = len(recording) // self.block_size
        max_rms = 0.0
        for i in range(block_count):
            block = recording[i * self.block_size : (i + 1) * self.block_size]
            rms = np.sqrt(np.mean(block ** 2))
            max_rms = max(max_rms, rms)

        self.threshold = max(max_rms * 3.0, 0.05)
        print(f"[Jabis] 감지 임계값이 {self.threshold:.4f}(으)로 설정되었습니다.")
        return self.threshold
