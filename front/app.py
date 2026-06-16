import os
from html import escape

import requests
import streamlit as st

from questions import QUESTIONS


API_URL = os.getenv("API_URL", "http://localhost:8000/recommend")


def request_recommendation(answers):
    response = requests.post(API_URL, json=answers, timeout=5)
    response.raise_for_status()
    return response.json()


st.set_page_config(page_title="약속 장소 추천", layout="centered")

st.markdown(
    """
    <style>
    .main .block-container {
        max-width: 760px;
        padding-top: 48px;
    }

    .app-title {
        color: #111111;
        font-size: 28px;
        font-weight: 900;
        text-align: center;
        margin-bottom: 46px;
    }

    .question-number {
        color: #fb6f8f;
        font-size: 38px;
        font-weight: 800;
        text-align: center;
        margin-bottom: 60px;
    }

    .question-label {
        color: #111111;
        font-size: 18px;
        font-weight: 700;
        text-align: center;
        margin-bottom: 110px;
        line-height: 1.7;
    }

    .result-title {
        color: #fb6f8f;
        font-size: 40px;
        font-weight: 900;
        text-align: center;
        margin-bottom: 30px;
    }

    .result-card {
        border: 1px solid #ffd4df;
        border-radius: 22px;
        padding: 40px 42px;
        background: #fff7f9;
        margin-bottom: 34px;
    }

    .result-area {
        color: #111111;
        font-size: 44px;
        font-weight: 900;
        text-align: center;
        margin-bottom: 24px;
    }

    .result-summary {
        color: #e85f80;
        background: #ffeaf0;
        border-radius: 14px;
        padding: 18px 20px;
        margin-bottom: 34px;
        text-align: center;
        font-weight: 700;
        font-size: 17px;
    }

    .result-label {
        color: #111111;
        font-size: 19px;
        font-weight: 800;
        margin-top: 26px;
        margin-bottom: 12px;
    }

    .result-text {
        color: #333333;
        font-size: 17px;
        line-height: 1.9;
    }

    .attraction-wrap {
        display: flex;
        flex-wrap: wrap;
        gap: 14px;
        margin-top: 16px;
    }

    .attraction-chip {
        color: #e85f80;
        background: white;
        border: 1px solid #ffd4df;
        border-radius: 999px;
        padding: 13px 18px;
        font-weight: 700;
        font-size: 16px;
    }

    div.stButton > button {
        width: 100%;
        min-height: 56px;
        margin-bottom: 24px;
        border: 0;
        border-radius: 999px;
        background: #fb6f8f;
        color: white;
        font-size: 16px;
        font-weight: 800;
        box-shadow: 0 14px 28px rgba(251, 111, 143, 0.28);
    }

    div.stButton > button:hover {
        border: 0;
        background: #f45f82;
        color: white;
    }

    div.stButton > button:focus {
        border: 0;
        color: white;
        box-shadow: 0 0 0 3px rgba(251, 111, 143, 0.25);
    }
    </style>
    """,
    unsafe_allow_html=True,
)

question_items = list(QUESTIONS.items())
total_questions = len(question_items)

if "step" not in st.session_state:
    st.session_state.step = 0

if "answers" not in st.session_state:
    st.session_state.answers = {}

if "result" not in st.session_state:
    st.session_state.result = None


if st.session_state.result is None:
    current_key, current_question = question_items[st.session_state.step]
    current_number = st.session_state.step + 1

    st.markdown('<div class="app-title">관계 유형 기반 약속 장소 추천</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="question-number">Q{current_number}.</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="question-label">{current_question["label"]}</div>', unsafe_allow_html=True)

    left, center, right = st.columns([1, 4, 1])

    with center:
        for option in current_question["options"]:
            if st.button(option, key=f"{current_key}_{option}"):
                st.session_state.answers[current_key] = option

                if st.session_state.step < total_questions - 1:
                    st.session_state.step += 1
                    st.rerun()

                try:
                    st.session_state.result = request_recommendation(st.session_state.answers)
                    st.rerun()
                except requests.exceptions.RequestException as error:
                    st.error("FastAPI 서버에서 추천 결과를 받아오지 못했습니다.")
                    st.info(f"요청 주소: {API_URL}")
                    st.exception(error)

        if st.session_state.step > 0:
            if st.button("이전 질문"):
                st.session_state.step -= 1
                st.rerun()

else:
    result = st.session_state.result
    item = result["recommendations"][0]
    attraction_chips = "".join(
        f'<span class="attraction-chip">{escape(attraction)}</span>'
        for attraction in item["attractions"]
    )
    result_html = (
        f'<div class="result-title">추천 결과</div>'
        f'<div class="result-card">'
        f'<div class="result-area">{escape(item["area"])}</div>'
        f'<div class="result-summary">{escape(result["summary"])}</div>'
        f'<div class="result-label">추천 장소 유형</div>'
        f'<div class="result-text">{escape(item["place_type"])}</div>'
        f'<div class="result-label">추천 이유</div>'
        f'<div class="result-text">{escape(item["reason"])}</div>'
        f'<div class="result-label">가볼거리 3가지</div>'
        f'<div class="attraction-wrap">{attraction_chips}</div>'
        f'</div>'
    )

    st.markdown(result_html, unsafe_allow_html=True)

    if st.button("다시 추천 받기"):
        st.session_state.step = 0
        st.session_state.answers = {}
        st.session_state.result = None
        st.rerun()
