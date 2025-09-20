import os
import streamlit as st
import google.generativeai as genai
from dotenv import load_dotenv
from prompts import SYSTEM_PROMPT, EMERGENCY_RESPONSE, HIGH_RISK_KEYWORDS

# --- 1. 초기 설정 ---

# .env 파일에서 환경 변수 로드
load_dotenv()

# Streamlit 페이지 설정
st.set_page_config(
    page_title="HeartTalk - 당신의 연애 코치",
    page_icon="💖",
    layout="centered",
)

# Google Generative AI 설정
try:
    genai.configure(api_key=os.environ["GOOGLE_API_KEY"])
    model = genai.GenerativeModel(
        model_name="gemini-1.5-flash",
        system_instruction=SYSTEM_PROMPT
    )
except Exception as e:
    st.error(f"Google API 키 설정에 실패했습니다: {e}")
    st.stop()

# --- 2. UI 구성 ---

st.title("💖 HeartTalk")
st.caption("당신의 마음을 들어주는 AI 연애 코치, 유진입니다.")

# 사이드바: 설정 패널
with st.sidebar:
    st.header("⚙️ 대화 설정")
    tone = st.radio("대화 톤 선택", ["다정하게", "현실적으로", "유머 섞인"], key="tone")
    length = st.select_slider("답변 길이", ["간단히", "보통", "자세히"], value="보통", key="length")
    
    if st.button("대화 내용 지우기"):
        st.session_state.messages = []
        st.rerun()

# --- 3. 채팅 로직 ---

# 세션 상태에 메시지 히스토리 초기화
if "messages" not in st.session_state:
    st.session_state.messages = []

# 이전 대화 내용 표시
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# 사용자 입력 처리
if prompt := st.chat_input("어떤 고민이 있으신가요?"):
    # 사용자가 입력한 내용 표시
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # --- 4. 안전 필터 및 AI 응답 생성 ---

    # 4.1. 긴급 상황 감지 (기본 필터)
    is_high_risk = any(keyword in prompt for keyword in HIGH_RISK_KEYWORDS)

    if is_high_risk:
        response_content = EMERGENCY_RESPONSE
        with st.chat_message("assistant"):
            st.warning(response_content) # 경고 스타일로 표시
        st.session_state.messages.append({"role": "assistant", "content": response_content})
        st.stop() # 긴급 상황 시, AI 호출 중단

    # 4.2. AI 모델 호출
    with st.chat_message("assistant"):
        with st.spinner("유진 코치가 고민을 듣고 있어요..."):
            try:
                # 대화 히스토리를 AI 모델에 전달
                chat_session = model.start_chat(
                    history=[
                        {"role": msg["role"], "parts": [msg["content"]]}
                        for msg in st.session_state.messages[:-1] # 마지막 사용자 입력은 제외
                    ]
                )
                
                # 사용자 설정(톤, 길이)을 포함하여 프롬프트 구성
                full_prompt = f"[톤: {tone}] [길이: {length}] \n사용자 질문: {prompt}"
                
                response = chat_session.send_message(full_prompt)
                response_content = response.text

                st.markdown(response_content)

            except Exception as e:
                response_content = f"죄송합니다, 답변을 생성하는 중 오류가 발생했습니다: {e}"
                st.error(response_content)

    # AI 응답을 메시지 히스토리에 추가
    st.session_state.messages.append({"role": "assistant", "content": response_content})