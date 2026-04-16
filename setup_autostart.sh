#!/bin/bash
# Jabis 자동 시작 등록 스크립트
#
# 이 스크립트는 Linux 환경에서 컴퓨터를 켤 때 Jabis가 자동으로 실행되도록
# systemd 유저 서비스 또는 autostart desktop entry를 등록합니다.
#
# 사용법: bash setup_autostart.sh

set -e

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
PYTHON_PATH="$(which python3)"

echo "========================================"
echo "  Jabis 자동 시작 등록"
echo "========================================"
echo ""
echo "Jabis 경로: $SCRIPT_DIR"
echo "Python 경로: $PYTHON_PATH"
echo ""

# 방법 선택
echo "자동 시작 방법을 선택하세요:"
echo "  1) XDG Autostart (데스크톱 환경 로그인 시 실행 - 추천)"
echo "  2) systemd 유저 서비스 (백그라운드 서비스로 실행)"
echo ""
read -p "선택 (1 또는 2): " choice

case $choice in
  1)
    # XDG Autostart
    AUTOSTART_DIR="$HOME/.config/autostart"
    mkdir -p "$AUTOSTART_DIR"

    cat > "$AUTOSTART_DIR/jabis.desktop" << EOF
[Desktop Entry]
Type=Application
Name=Jabis
Comment=박수를 치면 인사하고 스케줄을 알려주는 AI 비서
Exec=$PYTHON_PATH $SCRIPT_DIR/run_jabis.py --calibrate
Terminal=false
Hidden=false
X-GNOME-Autostart-enabled=true
EOF

    echo ""
    echo "[완료] XDG Autostart에 등록되었습니다."
    echo "  파일: $AUTOSTART_DIR/jabis.desktop"
    echo "  다음 로그인 시 자동으로 Jabis가 실행됩니다."
    ;;

  2)
    # systemd 유저 서비스
    SERVICE_DIR="$HOME/.config/systemd/user"
    mkdir -p "$SERVICE_DIR"

    cat > "$SERVICE_DIR/jabis.service" << EOF
[Unit]
Description=Jabis - 박수 감지 AI 비서
After=sound.target

[Service]
Type=simple
ExecStart=$PYTHON_PATH $SCRIPT_DIR/run_jabis.py --calibrate
Restart=on-failure
RestartSec=5
Environment=DISPLAY=:0
Environment=PULSE_SERVER=unix:/run/user/$(id -u)/pulse/native

[Install]
WantedBy=default.target
EOF

    systemctl --user daemon-reload
    systemctl --user enable jabis.service
    systemctl --user start jabis.service

    echo ""
    echo "[완료] systemd 유저 서비스로 등록되었습니다."
    echo "  서비스 상태 확인: systemctl --user status jabis"
    echo "  서비스 중지:      systemctl --user stop jabis"
    echo "  서비스 제거:      systemctl --user disable jabis"
    ;;

  *)
    echo "잘못된 선택입니다."
    exit 1
    ;;
esac

echo ""
echo "수동 실행: python3 $SCRIPT_DIR/run_jabis.py"
echo "스케줄 편집: $SCRIPT_DIR/config/schedule.json"
