import streamlit as st  # 웹 화면을 만드는 라이브러리
import pandas as pd     # 표 데이터를 다루는 라이브러리

# ── 1. 페이지 기본 설정 ──────────────────────────────
st.set_page_config(page_title="영업팀 매출 현황", layout="wide")  # 브라우저 탭 제목, 화면을 넓게 사용

# ── 데이터 불러오기 ─────────────────────────────────
FILE_NAME = "sales_sample.csv"                                # 불러올 파일 이름
NEEDED_COLUMNS = ["date", "region", "category", "sales", "quantity"]  # 꼭 있어야 하는 열

@st.cache_data  # 한 번 읽은 결과를 기억해 두고, 조건을 바꿔도 파일을 다시 읽지 않음
def load_data():
    df = pd.read_csv(FILE_NAME)  # 열 확인을 먼저 해야 해서 날짜 변환은 아래에서 따로 함
    return df

# [안전장치 1] 파일이 없으면 안내하고 멈춤
try:
    df = load_data()
except FileNotFoundError:
    st.error(f"데이터 파일 '{FILE_NAME}'을(를) 찾을 수 없습니다. "
             f"파일 이름이 맞는지, app.py와 같은 폴더에 있는지 확인해 주세요.")
    st.stop()  # 여기서 화면 그리기를 멈춤

# [안전장치 2] 필요한 열이 없으면 어떤 열인지 알려주고 멈춤
missing = [col for col in NEEDED_COLUMNS if col not in df.columns]  # 없는 열만 모으기
if missing:
    st.error(f"데이터에 꼭 필요한 열이 없습니다: {', '.join(missing)}. "
             f"CSV 파일의 첫 줄(열 이름)에 이 열을 추가해 주세요.")
    st.stop()

# 날짜·숫자 변환 (잘못된 값은 빈칸(NaT/NaN)으로 바꿔서 에러가 나지 않게 함)
df["date"] = pd.to_datetime(df["date"], errors="coerce")         # 날짜로 바꾸기
df["sales"] = pd.to_numeric(df["sales"], errors="coerce")        # 숫자로 바꾸기
df["quantity"] = pd.to_numeric(df["quantity"], errors="coerce")  # 숫자로 바꾸기
df = df.dropna(subset=["date", "sales"])                         # 날짜나 매출이 비어 있는 행은 제외

if len(df) == 0:  # 쓸 수 있는 행이 하나도 없으면 멈춤
    st.error("데이터 파일에 사용할 수 있는 행이 없습니다. "
             "date 열은 2026-01-01 형식, sales 열은 숫자로 들어 있는지 확인해 주세요.")
    st.stop()

# ── 2. 제목과 캡션 ───────────────────────────────────
st.title("영업팀 매출 현황")           # 화면 맨 위 큰 제목
st.caption("데이터 기준: 2026년 1~10월")  # 제목 아래 작은 회색 설명 글

# ── 3. 왼쪽 사이드바: 조건 선택 ──────────────────────
st.sidebar.header("조건 선택")  # 사이드바 제목

# (1) 지역: 여러 개 선택, 기본값은 전체 지역
region_list = sorted(df["region"].unique())                 # 데이터에 있는 지역 목록 (가나다순)
selected_regions = st.sidebar.multiselect("지역", region_list, default=region_list)

# (2) 카테고리: 드롭다운, 맨 앞에 '전체' 추가
category_list = ["전체"] + sorted(df["category"].unique())  # '전체' + 카테고리 목록
selected_category = st.sidebar.selectbox("카테고리", category_list)

# (3) 기간: 시작일~종료일 슬라이더
min_date = df["date"].min().date()                          # 데이터의 첫 날짜
max_date = df["date"].max().date()                          # 데이터의 마지막 날짜
if min_date < max_date:                                     # 날짜가 이틀 이상일 때만 슬라이더를 만들 수 있음
    start_date, end_date = st.sidebar.slider(
        "기간", min_value=min_date, max_value=max_date,
        value=(min_date, max_date),                         # 기본값: 전체 기간
    )
else:                                                       # 날짜가 하루뿐이면 슬라이더 대신 글자로 표시
    start_date, end_date = min_date, max_date
    st.sidebar.write(f"기간: {min_date}")

# ── 조건으로 데이터 걸러내기 → filtered ───────────────
cond_region = df["region"].isin(selected_regions)           # 조건1: 선택한 지역 안에 있으면 True
if selected_category == "전체":
    cond_category = True                                    # '전체'면 카테고리 조건 없음(모두 통과)
else:
    cond_category = df["category"] == selected_category     # 조건2: 고른 카테고리와 같으면 True
cond_date = df["date"].dt.date.between(start_date, end_date)  # 조건3: 기간 안에 있으면 True

filtered = df[cond_region & cond_category & cond_date]      # 세 조건을 모두 만족하는 행만 남김

# 필터 아래에 건수 표시
st.sidebar.write(f"선택 조건: {len(filtered):,}건 / 전체 {len(df):,}건")

# [안전장치 3] 조건에 맞는 데이터가 0건이면 안내만 하고, 지표·그래프·표는 그리지 않음
if len(filtered) == 0:
    st.warning("선택한 조건에 맞는 데이터가 없습니다. "
               "왼쪽에서 지역을 더 고르거나, 카테고리를 '전체'로 바꾸거나, 기간을 늘려 조건을 넓혀 보세요.")
    st.stop()

# ── 4. 본문: 탭 두 개 ────────────────────────────────
tab_summary, tab_detail = st.tabs(["요약", "상세 데이터"])  # 탭 이름 목록을 넣으면 탭이 순서대로 만들어진다

with tab_summary:  # '요약' 탭 안에 들어갈 내용
    total_sales = filtered["sales"].sum()        # 총매출 = 매출 열 합계
    order_count = len(filtered)                  # 주문건수 = 행(줄) 개수
    avg_sales = filtered["sales"].mean()         # 평균 주문액 = 매출 평균

    col1, col2, col3 = st.columns(3)       # 화면을 가로 3칸으로 나눔
    col1.metric("총매출", f"{total_sales:,.0f}원")      # :,.0f = 천 단위 쉼표 + 소수점 없이
    col2.metric("주문건수", f"{order_count:,}건")       # 건수도 쉼표 표시
    col3.metric("평균 주문액", f"{avg_sales:,.0f}원")   # 평균은 소수점 반올림해서 표시

    # 월별 매출 추이 (선 그래프)
    st.subheader("월별 매출 추이")                                   # 그래프 소제목
    monthly = filtered.groupby(filtered["date"].dt.to_period("M"))["sales"].sum()  # 날짜를 '월' 단위로 묶어 매출 합계
    monthly.index = monthly.index.astype(str)                          # 2026-01 같은 글자로 바꿔 x축에 표시
    st.line_chart(monthly, x_label="월", y_label="매출(원)")           # 선 그래프 그리기

    # 지역별 매출 (막대 그래프, 큰 순서)
    st.subheader("지역별 매출")                                       # 그래프 소제목
    region_sales = filtered.groupby("region")["sales"].sum().reset_index()   # 지역별 매출 합계를 표로 만들기
    st.bar_chart(region_sales, x="region", y="sales",
                 sort="-sales",                                        # -sales = 매출 큰 순서로 막대 정렬
                 x_label="지역", y_label="매출(원)")                   # 축 이름

with tab_detail:  # '상세 데이터' 탭 안에 들어갈 내용
    st.dataframe(filtered,
                 width="stretch",   # 표를 화면 폭에 꽉 맞춤
                 hide_index=True)   # 왼쪽 행 번호(0, 1, 2...) 숨기기
