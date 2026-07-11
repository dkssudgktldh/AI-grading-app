import streamlit as st
import re

# 페이지 기본 설정
st.set_page_config(page_title="중등 국어 서논술형 자동 채점 시스템", layout="wide")

st.title("📝 2회 고사 대비 서논술형 자동 채점 시스템")
st.markdown("---")

# 세션 상태 초기화 (채점 결과 저장용)
if "results" not in st.session_state:
    st.session_state.results = {}

# 사이드바: 세트 선택
set_choice = st.sidebar.selectbox(
    "채점할 문항 세트를 선택하세요",
    ["1세트 (심리학: 사회적 촉진과 억제)", "2세트 (과학: 정전기의 특징)", "3세트 (미술: AI 예술을 바라보는 시각)"]
)

# -------------------------------------------------------------------------
# 설명 방법별 핵심 언어 구조 및 키워드 정의
# -------------------------------------------------------------------------
METHOD_PATTERNS = {
    "정의": r"(이란|란|은|는).+(말한다|뜻한다|의미한다|이다)",
    "예시": r"(예를 들어|예를 들면|~의 예로는|~등이 있다|대표적이다)",
    "인과": r"(때문에|때문이다|인해|결과|원인은)",
    "분석": r"(이루어져 있다|구성된다|부분으로|요소|담기다)",
    "비교와 대조": r"(와 달리|과 달리|반면|반면에|차이점|공통점|서로 다르다|같지만)",
    "분류와 구분": r"(기준에 따라|종류로|나뉘다|묶이다|분류된다)"
}

# =========================================================================
# [1세트 채점 로직]
# =========================================================================
def grade_set_1(q1_1, q1_2, q1_3, q2_1, q2_method1, q2_2, q2_method2, q3_a_plan, q3_a_effect, q3_b_plan, q3_b_effect):
    score = 0
    logs = []
    
    # [서논술형 1] 채점 (각 1점)
    # (1)번 빈칸 허용 범위 체크
    if any(k in q1_1 for k in ["쉬운", "간단한", "노력이 덜", "친숙한"]):
        score += 1
        logs.append("서논술형 1-(1): [정답] 1.0점 (쉬운 과제 난이도 인지)")
    else:
        logs.append("서논술형 1-(1): [오답] 0.0점 (과제 난이도 조건 누락)")
        
    # (2)번 빈칸 허용 범위 체크
    if any(k in q1_2 for k in ["혼자", "홀로"]) and any(k in q1_2 for k in ["집중", "연습", "몰입"]):
        score += 1
        logs.append("서논술형 1-(2): [정답] 1.0점 (혼자 집중하는 환경 인지)")
    else:
        logs.append("서논술형 1-(2): [오답] 0.0점 ('혼자' 또는 '집중' 키워드 누락)")
        
    # (3)번 빈칸 체크 (오탈자 0.5점 감점)
    if "사회적 억제" in q1_3:
        score += 1
        logs.append("서논술형 1-(3): [정답] 1.0점 (사회적 억제 정확히 기술)")
    elif "사회적 억재" in q1_3:
        score += 0.5
        logs.append("서논술형 1-(3): [부분점수] 0.5점 (단순 모음 오탈자 감점)")
    else:
        logs.append("서논술형 1-(3): [오답] 0.0점 (개념 용어 오류)")

    # [서논술형 2] 채점 (각 2점, 총 4점)
    # 중복 필터
    if q2_method1 == q2_method2:
        logs.append("서논술형 2: [오답] 0.0점 (설명 방법 중복 사용 불가 조건 위배)")
    else:
        # 문장 1 검증
        s1_ok = True
        if not re.search(METHOD_PATTERNS[q2_method1], q2_1):
            s1_ok = False
            logs.append(f"서논술형 2-(1): [오답] 괄호 명칭({q2_method1})과 실제 서술 방식 불일치")
        if any(k in q2_1 for k in ["전하", "물레방아", "AI", "올림픽"]): # 오개념/타세트 키워드 유입 차단
            s1_ok = False
            logs.append("서논술형 2-(1): [오답] 타 제재(과학/미술) 내용 혼용으로 인한 오개념 판정")
        if s1_ok:
            score += 2
            logs.append(f"서논술형 2-(1): [정답] 2.0점 ({q2_method1} 조건 충족)")
            
        # 문장 2 검증
        s2_ok = True
        if not re.search(METHOD_PATTERNS[q2_method2], q2_2):
            s2_ok = False
            logs.append(f"서논술형 2-(2): [오답] 괄호 명칭({q2_method2})과 실제 서술 방식 불일치")
        if any(k in q2_2 for k in ["전하", "물레방아", "AI", "올림픽"]):
            s2_ok = False
            logs.append("서논술형 2-(2): [오답] 타 제재 내용 혼용으로 인한 오개념 판정")
        if s2_ok:
            score += 2
            logs.append(f"서논술형 2-(2): [정답] 2.0점 ({q2_method2} 조건 충족)")

    # [서논술형 3] 채점 (총 6점)
    # 시각 요소 (계획 1점, 효과 2점)
    if any(k in q3_a_plan for k in ["혼자", "독서실", "1인", "방", "홀로"]) and not any(k in q3_a_plan for k in ["친구", "함께", "도서관"]):
        score += 1
        if any(k in q3_a_effect for k in ["어렵거나", "도전이 필요한", "복잡한"]) and any(k in q3_a_effect for k in ["혼자", "집중", "연습"]):
            score += 2
            logs.append("서논술형 3-(시각): [정답] 3.0점 (차분한 혼자만의 연출 및 본문 근거 일치)")
        else:
            logs.append("서논술형 3-(시각): [부분점수] 1.0점 (연출 계획은 맞으나 효과 서술에 본문 근거 미비)")
    else:
        logs.append("서논술형 3-(시각): [오답] 0.0점 (어려운 과제 상황에 맞지 않는 연출 구성)")

    # 청각 요소 (계획 1점, 효과 2점)
    if any(k in q3_b_plan for k in ["고요", "소음 제거", "조용", "무음", "초침"]):
        score += 1
        if any(k in q3_b_effect for k in ["자극 최소화", "집중", "몰입", "익숙"]):
            score += 2
            logs.append("서논술형 3-(청각): [정답] 3.0점 (정적 소리 연출 및 몰입 효과 근거 부합)")
        else:
            logs.append("서논술형 3-(청각): [부분점수] 1.0점 (연출 계획은 맞으나 효과 서술에 본문 근거 미비)")
    else:
        logs.append("서논술형 3-(청각): [오답] 0.0점 (정적 분위기에 어긋나는 청각 연출)")

    return score, logs

# =========================================================================
# [2세트 채점 로직]
# =========================================================================
def grade_set_2(q1_1, q1_2, q1_3, q2_1, q2_method1, q2_2, q2_method2, q3_a_plan, q3_a_effect, q3_b_plan, q3_b_effect):
    score = 0
    logs = []
    
    # [서논술형 1] 채점 (각 1점)
    if "고여" in q1_1 and "물" in q1_1:
        score += 1
        logs.append("서논술형 1-(1): [정답] 1.0점 (고여 있는 물 비유 정확)")
    else:
        logs.append("서논술형 1-(1): [오답] 0.0점 (유동성 정지 비유 표현 미흡)")
        
    if any(k in q1_2 for k in ["이동하지", "머물러", "정지"]):
        score += 1
        logs.append("서논술형 1-(2): [정답] 1.0점 (전하의 부동성 인지)")
    else:
        logs.append("서논술형 1-(2): [오답] 0.0점 (전하의 상태 설명 부족)")
        
    if "전압" in q1_3 and any(k in q1_3 for k in ["위험하지", "피해가 없", "안전"]):
        score += 1
        logs.append("서논술형 1-(3): [정답] 1.0점 (높은 전압과 무해성 결론 도출)")
    else:
        logs.append("서논술형 1-(3): [오답] 0.0점 (위험성 판단 결론 미비)")

    # [서논술형 2] 채점 (각 2점, 총 4점)
    if q2_method1 == q2_method2:
        logs.append("서논술형 2: [오답] 0.0점 (설명 방법 중복 사용 불가 조건 위배)")
    else:
        # 문장 1 검증
        s1_ok = True
        if not re.search(METHOD_PATTERNS[q2_method1], q2_1):
            s1_ok = False
            logs.append(f"서논술형 2-(1): [오답] 괄호 명칭({q2_method1})과 실제 서술 방식 불일치")
        if any(k in q2_1 for k in ["사회적", "도서관", "AI", "올림픽"]):
            s1_ok = False
            logs.append("서논술형 2-(1): [오답] 타 제재 내용 혼용으로 인한 오개념 판정")
        if s1_ok:
            score += 2
            logs.append(f"서논술형 2-(1): [정답] 2.0점 ({q2_method1} 조건 충족)")
            
        # 문장 2 검증
        s2_ok = True
        if not re.search(METHOD_PATTERNS[q2_method2], q2_2):
            s2_ok = False
            logs.append(f"서논술형 2-(2): [오답] 괄호 명칭({q2_method2})과 실제 서술 방식 불일치")
        if any(k in q2_2 for k in ["사회적", "도서관", "AI", "올림픽"]):
            s2_ok = False
            logs.append("서논술형 2-(2): [오답] 타 제재 내용 혼용으로 인한 오개념 판정")
        if s2_ok:
            score += 2
            logs.append(f"서논술형 2-(2): [정답] 2.0점 ({q2_method2} 조건 충족)")

    # [서논술형 3] 채점 (총 6점)
    if any(k in q3_a_plan for k in ["댐", "호수", "웅덩이", "고여 있는"]):
        score += 1
        if any(k in q3_a_effect for k in ["전하가 이동하지", "머물러 있는", "흐르지 않는"]):
            score += 2
            logs.append("서논술형 3-(시각): [정답] 3.0점 (고여 있는 물의 성질 연출 및 본문 과학적 근거 일치)")
        else:
            logs.append("서논술형 3-(시각): [부분점수] 1.0점 (연출 계획은 맞으나 효과 서술에 본문 근거 미비)")
    else:
        logs.append("서논술형 3-(시각): [오답] 0.0점 (정전기 속성에 맞지 않는 유동적 시각 연출)")

    if any(k in q3_b_plan for k in ["소리 소거", "무음", "정막", "조용"]):
        score += 1
        if any(k in q3_b_effect for k in ["정(靜)", "움직이지 않아 조용", "흐르지 않는 성질"]):
            score += 2
            logs.append("서논술형 3-(청각): [정답] 3.0점 (조용한 청각 연출 및 한자 뜻 어원 근거 제시 완벽)")
        else:
            logs.append("서논술형 3-(청각): [부분점수] 1.0점 (연출 계획은 맞으나 효과 서술에 본문 근거 미비)")
    else:
        logs.append("서논술형 3-(청각): [오답] 0.0점 (정전기(靜) 어원에 상충하는 청각 연출)")

    return score, logs

# =========================================================================
# [3세트 채점 로직]
# =========================================================================
def grade_set_3(q1_1, q1_2, q1_3, q2_1, q2_method1, q2_2, q2_method2, q3_a_plan, q3_a_effect, q3_b_plan, q3_b_effect):
    score = 0
    logs = []
    
    # [서논술형 1] 채점 (각 1점)
    if "로봇" in q1_1 and "피겨" in q1_1:
        score += 1
        logs.append("서논술형 1-(1): [정답] 1.0점 (로봇의 피겨 스케이팅 비유 구조 성립)")
    else:
        logs.append("서논술형 1-(1): [오답] 0.0점 (비유 대상 누락)")
        
    if any(k in q1_2 for k in ["감정이 없", "철학이 없", "이야기가 없"]):
        score += 1
        logs.append("서논술형 1-(2): [정답] 1.0점 (AI 예술 부정 근거 정확 제시)")
    else:
        logs.append("서논술형 1-(2): [오답] 0.0점 (예술로 보지 않는 본문 속 근거 불충분)")
        
    if any(k in q1_3 for k in ["변화", "범주 확장", "상징적 가치"]):
        score += 1
        logs.append("서논술형 1-(3): [정답] 1.0점 (AI 작품이 가지는 의의/가치 도출 완벽)")
    else:
        logs.append("서논술형 1-(3): [오답] 0.0점 (상징적/변화적 가치 도출 미비)")

    # [서논술형 2] 채점 (각 2점, 총 4점)
    if q2_method1 == q2_method2:
        logs.append("서논술형 2: [오답] 0.0점 (설명 방법 중복 사용 불가 조건 위배)")
    else:
        # 문장 1 검증
        s1_ok = True
        if not re.search(METHOD_PATTERNS[q2_method1], q2_1):
            s1_ok = False
            logs.append(f"서논술형 2-(1): [오답] 괄호 명칭({q2_method1})과 실제 서술 방식 불일치")
        if any(k in q2_1 for k in ["사회적", "도서관", "전하", "정전기"]):
            s1_ok = False
            logs.append("서논술형 2-(1): [오답] 타 제재 내용 혼용으로 인한 오개념 판정")
        if s1_ok:
            score += 2
            logs.append(f"서논술형 2-(1): [정답] 2.0점 ({q2_method1} 조건 충족)")
            
        # 문장 2 검증
        s2_ok = True
        if not re.search(METHOD_PATTERNS[q2_method2], q2_2):
            s2_ok = False
            logs.append(f"서논술형 2-(2): [오답] 괄호 명칭({q2_method2})과 실제 서술 방식 불일치")
        if any(k in q2_2 for k in ["사회적", "도서관", "전하", "정전기"]):
            s2_ok = False
            logs.append("서논술형 2-(2): [오답] 타 제재 내용 혼용으로 인한 오개념 판정")
        if s2_ok:
            score += 2
            logs.append(f"서논술형 2-(2): [정답] 2.0점 ({q2_method2} 조건 충족)")

    # [서논술형 3] 채점 (총 6점)
    if any(k in q3_a_plan for k in ["선수", "땀", "눈물", "표정", "화가"]):
        score += 1
        if any(k in q3_a_effect for k in ["감정", "철학", "경험", "관점", "노력"]):
            score += 2
            logs.append("서논술형 3-(시각): [정답] 3.0점 (인간 고유 서사 시각 연출 및 내외부적 요소 근거 일치)")
        else:
            logs.append("서논술형 3-(시각): [부분점수] 1.0점 (연출 계획은 맞으나 효과 서술에 본문 근거 미비)")
    else:
        logs.append("서논술형 3-(시각): [오답] 0.0점 (인간 예술의 주체성이 나타나지 않는 연출)")

    if any(k in q3_b_plan for k in ["오케스트라", "음악", "환호", "박수"]):
        score += 1
        if any(k in q3_b_effect for k in ["마음의 울림", "감동", "감정 고조"]):
            score += 2
            logs.append("서논술형 3-(청각): [정답] 3.0점 (감정선 연계 청각 연출 및 마음의 울림 결론 도출 완벽)")
        else:
            logs.append("서논술형 3-(청각): [부분점수] 1.0점 (연출 계획은 맞으나 효과 서술에 본문 근거 미비)")
    else:
        logs.append("서논술형 3-(청각): [오답] 0.0점 (기계음과 차별화되지 않는 차가운 청각 분위기 연출)")

    return score, logs


# -------------------------------------------------------------------------
# 화면 UI 구성
# -------------------------------------------------------------------------
st.subheader(f"📍 현재 채점 중인 영역: {set_choice}")

# 서논술형 1 입력 폼
st.markdown("### [서·논술형 1] 표의 빈칸 요약 단어 작성")
col1, col2, col3 = st.columns(3)
with col1:
    q1_1 = st.text_input("(1)번 빈칸 답안", placeholder="예: 쉬운 과제")
with col2:
    q1_2 = st.text_input("(2)번 빈칸 답안", placeholder="예: 차분하게 혼자 집중함")
with col3:
    q1_3 = st.text_input("(3)번 빈칸 답안", placeholder="용어 입력")

st.markdown("---")

# 서논술형 2 입력 폼
st.markdown("### [서·논술형 2] 조건 활용 설명문 문장 작성")
q2_1 = st.text_area("(1)번 완성 문장 입력", placeholder="주어진 문장 뒤에 이어질 첫 번째 문장을 적으세요.")
q2_method1 = st.selectbox("(1)번에 사용한 설명 방법 선택", ["정의", "예시", "인과", "분석", "비교와 대조", "분류와 구분"], key="m1")

q2_2 = st.text_area("(2)번 완성 문장 입력", placeholder="이어질 두 번째 문장을 적으세요.")
q2_method2 = st.selectbox("(2)번에 사용한 설명 방법 선택", ["정의", "예시", "인과", "분석", "비교와 대조", "분류와 구분"], key="m2")

st.markdown("---")

# 서논술형 3 입력 폼
st.markdown("### [서·논술형 3] 영상 매체 기획안(시·청각 요소 및 효과)")
col_a, col_b = st.columns(2)
with col_a:
    st.markdown("**시각 요소(Ⓐ) 계획 및 효과**")
    q3_a_plan = st.text_input("시각 요소(Ⓐ) 연출 계획", placeholder="화면 연출 방식을 기술하세요.")
    q3_a_effect = st.text_area("시각 요소(Ⓐ)의 효과 및 근거", placeholder="본문 내용을 바탕으로 효과를 서술하세요.")
with col_b:
    st.markdown("**청각 요소(Ⓑ) 계획 및 효과**")
    q3_b_plan = st.text_input("청각 요소(Ⓑ) 연출 계획", placeholder="배경음이나 효과음 설정을 기술하세요.")
    q3_b_effect = st.text_area("청각 요소(Ⓑ)의 효과 및 근거", placeholder="본문 내용을 바탕으로 효과를 서술하세요.")

st.markdown("---")

# 채점 버튼 액션
if st.button("🚀 즉시 자동 채점 실행", type="primary"):
    total_score = 0
    detailed_logs = []
    
    if "1세트" in set_choice:
        total_score, detailed_logs = grade_set_1(q1_1, q1_2, q1_3, q2_1, q2_method1, q2_2, q2_method2, q3_a_plan, q3_a_effect, q3_b_plan, q3_b_effect)
    elif "2세트" in set_choice:
        total_score, detailed_logs = grade_set_2(q1_1, q1_2, q1_3, q2_1, q2_method1, q2_2, q2_method2, q3_a_plan, q3_a_effect, q3_b_plan, q3_b_effect)
    elif "3세트" in set_choice:
        total_score, detailed_logs = grade_set_3(q1_1, q1_2, q1_3, q2_1, q2_method1, q2_2, q2_method2, q3_a_plan, q3_a_effect, q3_b_plan, q3_b_effect)
        
    # 결과 화면 시각화
    st.markdown(f"## 📊 최종 채점 점수: `{total_score}점` / 13.0점 만점")
    
    st.markdown("### 🔍 세부 문항별 평가 리포트")
    for log in detailed_logs:
        if "[정답]" in log:
            st.success(log)
        elif "[부분점수]" in log:
            st.warning(log)
        else:
            st.error(log)