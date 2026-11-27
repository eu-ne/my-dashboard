import sys
import io

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
import pandas as pd  # 표 데이터를 다루는 라이브러리

# CSV 파일 불러오기 (한글이 깨지지 않도록 utf-8로 읽기)
df = pd.read_csv("sales_sample.csv", encoding="utf-8")

# 1. 행·열 개수 확인
print("===== 1. 행·열 개수 =====")
print("행 개수:", df.shape[0])  # shape[0] = 행(줄) 수
print("열 개수:", df.shape[1])  # shape[1] = 열(칸) 수
print()

# 2. 열 이름과 자료형 확인
print("===== 2. 열 이름과 자료형 =====")
print(df.dtypes)  # 각 열이 숫자(int64)인지 글자(object)인지 보여줌
print()

# 3. 열별 빈칸(결측치) 개수 확인
print("===== 3. 열별 빈칸 개수 =====")
print(df.isnull().sum())  # 빈칸이면 True(1)로 세어서 열별로 더함
print()

# 4. 숫자 열 요약 통계 (sales, quantity)
print("===== 4. 숫자 열 요약 =====")
print(df.describe())  # 개수, 평균, 표준편차, 최소, 사분위수, 최대값
print()

# 5. 서울 지역 + 매출 10만 원 이상인 주문만 골라내기
print("===== 5. 서울 & 매출 10만 원 이상 주문 =====")
is_seoul = df["region"] == "서울"         # 조건1: 지역이 '서울'인 행은 True
is_big = df["sales"] >= 100000            # 조건2: 매출이 10만 원 이상인 행은 True
seoul_big = df[is_seoul & is_big]         # 두 조건이 모두 True인 행만 남김 (& = 그리고)
print("건수:", len(seoul_big))            # 남은 행의 개수 = 주문 건수
print()

# 6. 지역별 매출 합계 (큰 순서)
print("===== 6. 지역별 매출 합계 (큰 순서) =====")
region_sales = df.groupby("region")["sales"].sum()          # 지역별로 묶어서 매출 더하기
region_sales = region_sales.sort_values(ascending=False)    # 큰 값이 위로 오게 정렬 (내림차순)
print(region_sales)
