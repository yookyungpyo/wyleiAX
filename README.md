# Jabis - 박수치면 인사하는 AI 비서

컴퓨터를 켜고 박수를 치면 인사하고 오늘의 스케줄을 음성으로 알려주는 개인 AI 비서입니다.

## 기능

- **박수 감지**: 마이크로 실시간 오디오를 분석하여 박수 소리를 감지
- **시간대별 인사**: 아침/오후/저녁/밤에 맞는 인사말 제공
- **스케줄 안내**: JSON 파일에 등록된 오늘의 일정을 음성으로 안내
- **자동 보정**: 주변 소음에 맞게 감지 민감도를 자동 조절
- **자동 시작**: 컴퓨터 부팅 시 자동으로 실행되도록 설정 가능

## 설치

```bash
pip install -r requirements.txt
```

### 시스템 요구사항
- Python 3.8+
- 마이크 (내장 또는 외장)
- 스피커/이어폰
- Linux: `portaudio` 필요 → `sudo apt install portaudio19-dev`
- macOS: `brew install portaudio`

## 사용법

### 기본 실행
```bash
python run_jabis.py
```

### 주변 소음 자동 보정 후 실행 (추천)
```bash
python run_jabis.py --calibrate
```

### 감지 민감도 조절
```bash
python run_jabis.py --threshold 0.3  # 낮을수록 민감
```

### 컴퓨터 시작 시 자동 실행 등록
```bash
bash setup_autostart.sh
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
    └── scheduler.py        # 스케줄 관리 모듈
```
