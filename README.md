# 📊 Easy-Lab Plotter

물리학 실험 데이터를 자동으로 시각화하고 분석하는 Streamlit 웹 애플리케이션

![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)
![Streamlit](https://img.shields.io/badge/Streamlit-1.28+-red.svg)
![License](https://img.shields.io/badge/License-MIT-green.svg)

## ✨ 주요 기능

### 📁 데이터 입력 (2가지 방식)
- **📂 파일 업로드**: CSV 파일 직접 업로드
- **✍️ 직접 붙여넣기**: Excel 데이터를 복사-붙여넣기

### 🛠️ 스마트 수식 계산기
- 한글/영문 변수명 완벽 지원
- 자동 컬럼명 정리 (괄호, 공백 제거)
- 단위 자동 포함 (예: `속도(m/s)`)
- **세션 상태 기반**: 추가한 변수가 사라지지 않음!

### 📈 4가지 그래프 유형
- 산점도 (Scatter Plot)
- 선 그래프 (Line Chart)
- 막대 그래프 (Bar Chart)
- 영역 그래프 (Area Chart)

### 📊 선형 회귀 분석
- 자동 추세선 생성
- 기울기, 절편, R² 계산
- 회귀 방정식 표시
- 분석 결과 해석 제공

### 🎚️ 축 상세 설정
- X/Y축 최소값, 최대값 조정
- 눈금 간격 커스터마이징
- 자동/수동 전환

## 🚀 빠른 시작

### 로컬 실행

```bash
# 1. 저장소 클론
git clone https://github.com/YOUR_USERNAME/easy-lab-plotter.git
cd easy-lab-plotter

# 2. 패키지 설치
pip install -r requirements.txt

# 3. 앱 실행
streamlit run app.py
```

브라우저에서 `http://localhost:8501` 접속

## 📖 사용 방법

### 1️⃣ 데이터 입력

#### 방법 A: 파일 업로드
```csv
시간(s),속도(m/s),거리(m)
0,0,0
1,9.8,4.9
2,19.6,19.6
3,29.4,44.1
```

#### 방법 B: 직접 붙여넣기
Excel이나 다른 소스에서 복사한 데이터를 직접 붙여넣기

### 2️⃣ 변수 계산 (선택)

**예시 1: 가속도 계산**
- 변수 이름: `가속도`
- 수식: `속도 / 시간`
- 단위: `m/s²`
- 결과: `가속도(m/s²)` 컬럼 생성

**예시 2: 운동에너지 계산**
- 변수 이름: `운동에너지`
- 수식: `0.5 * 질량 * 속도 ** 2`
- 단위: `J`
- 결과: `운동에너지(J)` 컬럼 생성

### 3️⃣ 그래프 생성 및 분석

1. X축, Y축 변수 선택
2. 그래프 유형 선택
3. 필요시 축 범위 조정
4. 회귀 분석 결과 확인 (산점도/선 그래프)

## 🎓 사용 사례

### 물리학 실험
- **자유낙하 운동**: 시간-속도 그래프, 가속도 계산
- **옴의 법칙**: 전압-전류 그래프, 저항 계산
- **포물선 운동**: 궤적 분석, 초기 속도 계산

### 화학 실험
- 농도-흡광도 곡선
- 반응 속도 분석

### 생물학 실험
- 성장 곡선 분석
- 효소 반응 속도

## 🛠️ 기술 스택

- **Frontend**: Streamlit
- **시각화**: Plotly
- **데이터 처리**: Pandas, NumPy
- **분석**: Scikit-learn

## 📋 필수 요구사항

- Python 3.8 이상
- 권장 브라우저: Chrome, Firefox, Safari

## 🎨 디자인 특징

- 🌿 초록색 테마 (물리학/자연과학 친화적)
- 📱 반응형 디자인
- 🎯 직관적인 사용자 인터페이스
- ♿ 접근성 고려

## 🤝 기여하기

기여는 언제나 환영합니다!

1. Fork the Project
2. Create your Feature Branch (`git checkout -b feature/AmazingFeature`)
3. Commit your Changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the Branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📝 라이선스

MIT License - 자세한 내용은 `LICENSE` 파일 참조

## 👨‍💻 개발자

물리학과 학생들을 위한 실험 데이터 분석 도구

## 📞 문의

문제가 발생하거나 제안사항이 있으시면 [Issues](https://github.com/YOUR_USERNAME/easy-lab-plotter/issues)에 등록해주세요.

---

**Made with ❤️ for Physics Students**
