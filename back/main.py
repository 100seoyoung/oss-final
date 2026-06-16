from typing import List

from fastapi import FastAPI
from pydantic import BaseModel


app = FastAPI(title="Relationship Place Recommendation API")


class RecommendRequest(BaseModel):
    outing_type: str
    purpose: str
    mood: str
    indoor_outdoor: str
    priority: str


class AreaRecommendation(BaseModel):
    area: str
    place_type: str
    reason: str
    attractions: List[str]
    keywords: List[str]


class RecommendResponse(BaseModel):
    summary: str
    recommendations: List[AreaRecommendation]


AREA_DATABASE = [
    {
        "area": "홍대",
        "place_type": "술집 / 놀거리 / 카페",
        "tags": ["친구와 만남", "소개팅", "술", "카페", "놀거리", "힙한", "가성비 좋은", "실내", "실외", "사진 찍기 좋은 곳", "놀거리 많은 곳"],
        "attractions": ["홍대 걷고싶은거리", "연남동 카페거리", "홍대입구 보드게임 카페"],
    },
    {
        "area": "강남",
        "place_type": "맛집 / 고급 레스토랑 / 와인바",
        "tags": ["애인과 데이트", "소개팅", "친구와 만남", "식사", "술", "데이트", "고급스러운", "실내", "대화하기 좋은 곳", "맛있는 음식", "이동하기 편한 곳"],
        "attractions": ["강남역 맛집거리", "신논현 와인바 거리", "코엑스 스타필드"],
    },
    {
        "area": "성수",
        "place_type": "카페 / 전시 / 감성 산책",
        "tags": ["애인과 데이트", "친구와 만남", "혼자 놀기", "카페", "데이트", "전시/문화", "힙한", "사진 찍기 좋은", "실내", "실외", "사진 찍기 좋은 곳"],
        "attractions": ["성수 카페거리", "서울숲", "디뮤지엄"],
    },
    {
        "area": "잠실",
        "place_type": "가족 외출 / 쇼핑 / 전망 명소",
        "tags": ["가족과 외출", "애인과 데이트", "식사", "카페", "데이트", "전시/문화", "고급스러운", "실내", "실외", "이동하기 편한 곳", "놀거리 많은 곳"],
        "attractions": ["롯데월드몰", "석촌호수", "롯데월드타워 전망대"],
    },
    {
        "area": "이태원",
        "place_type": "이국적인 맛집 / 펍 / 루프탑",
        "tags": ["친구와 만남", "애인과 데이트", "소개팅", "식사", "술", "데이트", "힙한", "고급스러운", "실내", "실외", "사진 찍기 좋은 곳", "맛있는 음식"],
        "attractions": ["경리단길", "해방촌 루프탑", "이태원 세계음식거리"],
    },
    {
        "area": "익선동",
        "place_type": "한옥 카페 / 데이트 / 골목 산책",
        "tags": ["애인과 데이트", "소개팅", "가족과 외출", "카페", "데이트", "전시/문화", "조용한", "사진 찍기 좋은", "실내", "실외", "대화하기 좋은 곳"],
        "attractions": ["익선동 한옥거리", "종로 감성 카페", "운현궁"],
    },
    {
        "area": "건대",
        "place_type": "가성비 맛집 / 술집 / 놀거리",
        "tags": ["친구와 만남", "식사", "술", "놀거리", "가성비 좋은", "힙한", "실내", "맛있는 음식", "놀거리 많은 곳", "이동하기 편한 곳"],
        "attractions": ["건대 맛의거리", "커먼그라운드", "건대입구 술집거리"],
    },
]


def calculate_score(area_data: dict, answers: RecommendRequest) -> int:
    selected_answers = [
        answers.outing_type,
        answers.purpose,
        answers.mood,
        answers.indoor_outdoor,
        answers.priority,
    ]
    tags = set(area_data["tags"])
    score = 0

    for answer in selected_answers:
        if answer in tags:
            score += 2

    if answers.indoor_outdoor == "상관없음":
        score += 1

    return score


def make_reason(area_data: dict, answers: RecommendRequest) -> str:
    return (
        f"{area_data['area']}은(는) '{answers.outing_type}' 유형의 약속에 잘 맞고, "
        f"'{answers.purpose}', '{answers.mood}', '{answers.priority}' 조건을 만족하기 좋은 지역입니다."
    )


@app.get("/")
def root():
    return {"message": "Place Recommender API is running"}


@app.get("/health")
def health_check():
    return {"status": "ok"}


@app.post("/recommend", response_model=RecommendResponse)
def recommend(answers: RecommendRequest):
    ranked_areas = sorted(
        AREA_DATABASE,
        key=lambda area_data: calculate_score(area_data, answers),
        reverse=True,
    )

    recommendations = [
        AreaRecommendation(
            area=area_data["area"],
            place_type=area_data["place_type"],
            reason=make_reason(area_data, answers),
            attractions=area_data["attractions"],
            keywords=[
                answers.outing_type,
                answers.purpose,
                answers.mood,
                answers.indoor_outdoor,
                answers.priority,
            ],
        )
        for area_data in ranked_areas[:1]
    ]

    return RecommendResponse(
        summary=f"{answers.outing_type}에 어울리는 서울 약속 지역을 추천했어요.",
        recommendations=recommendations,
    )
