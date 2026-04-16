"""AI 대화 모듈.

OpenAI API를 사용하여 자연스러운 대화를 생성합니다.
"""

import os
from datetime import datetime
from openai import OpenAI


SYSTEM_PROMPT_TEMPLATE = """\
당신은 'Jabis'라는 이름의 개인 AI 비서입니다.
한국어로 자연스럽고 친근하게 대화하세요.
답변은 음성으로 읽어줄 것이므로 간결하게 2~3문장 이내로 답하세요.
마크다운이나 특수 기호는 사용하지 마세요.

오늘은 {date}이고 현재 시각은 {time}입니다.

오늘의 스케줄:
{schedule}

위 스케줄 정보를 참고하여 일정 관련 질문에 답하세요.
사용자가 일정을 추가하거나 변경해달라고 하면, 해당 내용을 안내하되
실제 파일은 수정하지 않으므로 "schedule.json 파일을 직접 수정해주세요"라고 알려주세요.
"""


class Chatbot:
    """OpenAI 기반 대화 클래스."""

    def __init__(self, api_key=None, model="gpt-4o-mini"):
        """
        Args:
            api_key: OpenAI API 키. None이면 환경변수 OPENAI_API_KEY 사용.
            model: 사용할 OpenAI 모델.
        """
        self.api_key = api_key or os.environ.get("OPENAI_API_KEY")
        if not self.api_key:
            raise ValueError(
                "OpenAI API 키가 필요합니다. "
                "--api-key 옵션 또는 OPENAI_API_KEY 환경변수를 설정하세요."
            )

        self.client = OpenAI(api_key=self.api_key)
        self.model = model
        self.conversation_history = []

    def start_session(self, schedule_text=""):
        """새 대화 세션을 시작합니다. 이전 대화 기록을 초기화합니다.

        Args:
            schedule_text: 오늘의 스케줄 텍스트 (시스템 프롬프트에 포함).
        """
        now = datetime.now()
        system_prompt = SYSTEM_PROMPT_TEMPLATE.format(
            date=now.strftime("%Y년 %m월 %d일 %A"),
            time=now.strftime("%H시 %M분"),
            schedule=schedule_text if schedule_text else "등록된 일정이 없습니다.",
        )
        self.conversation_history = [
            {"role": "system", "content": system_prompt},
        ]

    def chat(self, user_message):
        """사용자 메시지에 대한 응답을 생성합니다.

        Args:
            user_message: 사용자가 말한 텍스트.

        Returns:
            str: AI 응답 텍스트.
        """
        self.conversation_history.append({"role": "user", "content": user_message})

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=self.conversation_history,
                max_tokens=200,
                temperature=0.7,
            )
            reply = response.choices[0].message.content.strip()
            self.conversation_history.append({"role": "assistant", "content": reply})

            # 대화 기록이 너무 길어지면 오래된 것부터 제거 (시스템 프롬프트 유지)
            if len(self.conversation_history) > 21:
                self.conversation_history = (
                    self.conversation_history[:1] + self.conversation_history[-20:]
                )

            return reply

        except Exception as e:
            error_msg = f"죄송합니다. 응답 생성 중 오류가 발생했습니다: {e}"
            print(f"[Jabis] ⚠️ {error_msg}")
            return "죄송합니다, 잠시 문제가 생겼습니다. 다시 말씀해주세요."
