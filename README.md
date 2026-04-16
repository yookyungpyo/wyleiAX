# Jabis - 박수치면 대화하는 AI 비서

컴퓨터를 켜고 박수를 치면 인사하고 오늘의 스케줄을 음성으로 알려준 뒤,
자유롭게 음성 대화를 할 수 있는 개인 AI 비서입니다.

## 기능

- **박수 감지**: 마이크로 실시간 오디오를 분석하여 박수 소리를 감지
- **시간대별 인사**: 아침/오후/저녁/밤에 맞는 인사말 제공
- **스케줄 안내**: JSON 파일에 등록된 오늘의 일정을 음성으로 안내
- **음성 대화**: 박수 후 Jabis와 자유롭게 음성으로 대화 (OpenAI 기반)
- **자동 보정**: 주변 소음에 맞게 감지 민감도를 자동 조절
- **자동 시작**: 컴퓨터 부팅 시 자동으로 실행되도록 설정 가능

## 동작 흐름

```
박수 감지 → 인사 + 스케줄 안내 → 음성 대화 모드
                                    ├── 말하기 → AI 응답 → 반복
                                    └── "종료" → 다시 박수 대기
```

## 설치

```bash
pip install -r requirements.txt
```

### 시스템 요구사항
- Python 3.8+
- 마이크 (내장 또는 외장)
- 스피커/이어폰
- OpenAI API 키 (대화 기능 사용 시)
- Linux: `portaudio` 필요 → `sudo apt install portaudio19-dev`
- macOS: `brew install portaudio`

## 사용법

### 기본 실행 (대화 기능 포함)
```bash
# 환경변수로 API 키 설정
export OPENAI_API_KEY="sk-your-key-here"
python run_jabis.py --calibrate

# 또는 직접 API 키 전달
python run_jabis.py --calibrate --api-key sk-your-key-here
```

### 대화 없이 인사+스케줄만 (API 키 불필요)
```bash
python run_jabis.py
```

### 감지 민감도 조절
```bash
python run_jabis.py --threshold 0.3  # 낮을수록 민감
```

### 다른 AI 모델 사용
```bash
python run_jabis.py --model gpt-4o
```

### 컴퓨터 시작 시 자동 실행 등록
```bash
bash setup_autostart.sh
```

## 대화 예시

```
[Jabis] 👏 박수가 감지되었습니다!
[Jabis] 🔊 좋은 아침입니다! 오늘은 04월 16일 목요일입니다. 1번. 11:00에 1:1 미팅.
[Jabis] 🔊 무엇을 도와드릴까요? 종료라고 말하면 대화를 끝냅니다.
[Jabis] 🎤 듣고 있습니다...
[Jabis] 📝 인식: "오늘 날씨 어때"
[Jabis] 🔊 오늘 서울 날씨는 맑고 기온은 18도 정도입니다. 가벼운 겉옷 챙기시면 좋겠어요!
[Jabis] 🎤 듣고 있습니다...
[Jabis] 📝 인식: "종료"
[Jabis] 🔊 알겠습니다. 필요하면 언제든 박수를 쳐주세요!
```

## 스케줄 설정

`config/schedule.json` 파일을 편집하여 일정을 등록하세요:

```json
{
  "weekly": {
    "Monday": [
      {"time": "09:00", "task": "주간 회의"},
      {"time": "14:00", "task": "프로젝트 리뷰"}
    ]
  },
  "dates": {
    "2026-04-20": [
      {"time": "12:00", "task": "생일 파티"}
    ]
  }
}
```

- `weekly`: 요일별 반복 일정 (Monday~Sunday)
- `dates`: 특정 날짜 일정 (YYYY-MM-DD 형식)

## 프로젝트 구조

```
wyleiAX/
├── run_jabis.py           # 실행 스크립트
├── setup_autostart.sh     # 자동 시작 등록 스크립트
├── requirements.txt       # Python 의존성
├── config/
│   └── schedule.json      # 스케줄 설정 파일
└── jabis/
    ├── __init__.py
    ├── jarvis.py           # 메인 Jabis 클래스
    ├── clap_detector.py    # 박수 감지 모듈
    ├── speaker.py          # 음성 출력(TTS) 모듈
    ├── listener.py         # 음성 인식(STT) 모듈
    ├── chatbot.py          # AI 대화 모듈 (OpenAI)
    └── scheduler.py        # 스케줄 관리 모듈
```
