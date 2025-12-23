import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import numpy as np
from sklearn.linear_model import LinearRegression
from sklearn.preprocessing import PolynomialFeatures
from sklearn.metrics import r2_score
import re
import io

# 페이지 설정
st.set_page_config(
    page_title="Easy-Lab Plotter",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 커스텀 CSS로 디자인 개선
st.markdown("""
<style>
    .stApp {
        background-color: #FFFFFF !important;
        color: #000000 !important;
    }
    
    section[data-testid="stSidebar"] {
        background-color: #E8F5E9 !important;
        border-right: 1px solid #C8E6C9;
    }
    
    section[data-testid="stSidebar"] p,
    section[data-testid="stSidebar"] span,
    section[data-testid="stSidebar"] label,
    section[data-testid="stSidebar"] div {
        color: #1B5E20 !important;
    }
    
    h1 {
        color: #1B5E20 !important;
        font-weight: 800 !important;
        text-align: center;
        padding-bottom: 1rem;
        border-bottom: 2px solid #E8F5E9;
    }
    
    h2, h3 {
        color: #2E7D32 !important;
        font-weight: 700 !important;
    }
    
    .subtitle {
        text-align: center;
        color: #000000 !important;
        font-size: 1.2rem;
        margin-bottom: 2rem;
        font-weight: 500;
    }
    
    .block-container {
        background-color: #FFFFFF !important;
        padding-top: 2rem !important;
        color: #000000 !important;
    }
    
    .stat-box {
        background-color: #F1F8E9;
        border: 2px solid #81C784;
        padding: 1.5rem;
        border-radius: 12px;
        color: #000000 !important;
        margin: 1rem 0;
        text-align: center;
        box-shadow: 0 4px 6px rgba(0,0,0,0.05);
    }
    
    .stat-label {
        font-size: 1rem;
        font-weight: 600;
        color: #2E7D32 !important;
        margin-bottom: 0.5rem;
    }
    
    .stat-value {
        font-size: 2rem;
        font-weight: 800;
        color: #000000 !important;
    }
    
    .upload-section {
        border: 2px dashed #4CAF50;
        background-color: #F9FBE7;
        border-radius: 15px;
        padding: 3rem;
        margin: 2rem 0;
        text-align: center;
    }
    
    .stSelectbox label, .stNumberInput label, .stFileUploader label, .stTextInput label {
        color: #000000 !important;
        font-weight: 600 !important;
    }
    
    .streamlit-expanderHeader {
        color: #000000 !important;
        background-color: #F1F8E9 !important;
    }
</style>
""", unsafe_allow_html=True)

# ============================================
# 헬퍼 함수들
# ============================================

def clean_column_name(col_name):
    """컬럼명에서 공백과 특수문자를 제거하여 계산용 이름 생성"""
    cleaned = re.sub(r'\([^)]*\)', '', col_name)
    cleaned = cleaned.strip()
    cleaned = cleaned.replace(' ', '_')
    cleaned = re.sub(r'[^\w가-힣]', '', cleaned)
    return cleaned if cleaned else col_name

def initialize_session_state():
    """세션 상태 초기화"""
    if 'df' not in st.session_state:
        st.session_state.df = None
    if 'df_calc' not in st.session_state:
        st.session_state.df_calc = None
    if 'df_filtered' not in st.session_state:
        st.session_state.df_filtered = None
    if 'column_mapping' not in st.session_state:
        st.session_state.column_mapping = {}
    if 'clean_to_original' not in st.session_state:
        st.session_state.clean_to_original = {}
    if 'uploaded_file_name' not in st.session_state:
        st.session_state.uploaded_file_name = None

def load_data(uploaded_file):
    """CSV 파일 로드 및 세션 상태 업데이트"""
    try:
        df = pd.read_csv(uploaded_file)
        
        column_mapping = {}
        clean_to_original = {}
        
        for col in df.columns:
            clean_name = clean_column_name(col)
            if clean_name in clean_to_original:
                counter = 1
                while f"{clean_name}_{counter}" in clean_to_original:
                    counter += 1
                clean_name = f"{clean_name}_{counter}"
            
            column_mapping[col] = clean_name
            clean_to_original[clean_name] = col
        
        df_calc = df.copy()
        df_calc.columns = [column_mapping[col] for col in df.columns]
        
        st.session_state.df = df
        st.session_state.df_calc = df_calc
        st.session_state.df_filtered = None  # 필터 초기화
        st.session_state.column_mapping = column_mapping
        st.session_state.clean_to_original = clean_to_original
        st.session_state.uploaded_file_name = uploaded_file.name
        
        return True
    except Exception as e:
        st.error(f"❌ 파일 읽기 오류: {str(e)}")
        return False

# ============================================
# 메인 앱
# ============================================

initialize_session_state()

# 헤더
st.markdown("# 📊 Easy-Lab Plotter")
st.markdown('<p class="subtitle">물리학 실험 데이터를 자동으로 시각화하고 분석하세요</p>', unsafe_allow_html=True)

# 사이드바
with st.sidebar:
    st.header("📁 데이터 입력")
    
    # 탭 생성
    tab1, tab2 = st.tabs(["📂 파일 업로드", "✍️ 직접 붙여넣기"])
    
    # 탭 1: 파일 업로드
    with tab1:
        uploaded_file = st.file_uploader(
            "CSV 파일을 업로드하세요",
            type=['csv'],
            key="csv_uploader",
            help="물리 실험 데이터가 포함된 CSV 파일을 선택하세요"
        )
        
        if uploaded_file is not None:
            if st.session_state.uploaded_file_name != uploaded_file.name:
                if load_data(uploaded_file):
                    st.success(f"✅ '{uploaded_file.name}' 파일이 로드되었습니다!")
    
    # 탭 2: 텍스트 직접 입력
    with tab2:
        st.markdown("""
        **Excel이나 다른 곳에서 데이터를 복사해서 붙여넣으세요!**
        
        #### 📝 입력 형식:
        - 첫 줄: 컬럼 이름 (쉼표로 구분)
        - 둘째 줄부터: 데이터 (쉼표로 구분)
        """)
        
        example_data = """시간(s),속도(m/s),거리(m)
0,0,0
1,9.8,4.9
2,19.6,19.6
3,29.4,44.1"""
        
        st.code(example_data, language=None)
        
        text_input = st.text_area(
            "데이터를 붙여넣으세요 (CSV 형식):",
            height=200,
            placeholder="시간(s),속도(m/s)\n0,0\n1,9.8\n2,19.6\n...",
            key="text_data_input"
        )
        
        if st.button("✅ 데이터 적용하기", type="primary", key="apply_text_data"):
            if not text_input or text_input.strip() == "":
                st.error("⚠️ 데이터를 입력해주세요.")
            else:
                try:
                    text_io = io.StringIO(text_input)
                    df_temp = pd.read_csv(text_io)
                    
                    if len(df_temp) == 0:
                        st.error("⚠️ 데이터가 비어있습니다.")
                    elif len(df_temp.columns) == 0:
                        st.error("⚠️ 컬럼이 없습니다. 첫 줄에 컬럼명을 입력하세요.")
                    else:
                        column_mapping = {}
                        clean_to_original = {}
                        
                        for col in df_temp.columns:
                            clean_name = clean_column_name(col)
                            if clean_name in clean_to_original:
                                counter = 1
                                while f"{clean_name}_{counter}" in clean_to_original:
                                    counter += 1
                                clean_name = f"{clean_name}_{counter}"
                            
                            column_mapping[col] = clean_name
                            clean_to_original[clean_name] = col
                        
                        df_calc = df_temp.copy()
                        df_calc.columns = [column_mapping[col] for col in df_temp.columns]
                        
                        st.session_state.df = df_temp
                        st.session_state.df_calc = df_calc
                        st.session_state.df_filtered = None
                        st.session_state.column_mapping = column_mapping
                        st.session_state.clean_to_original = clean_to_original
                        st.session_state.uploaded_file_name = "직접입력데이터"
                        
                        st.success(f"✅ 데이터가 성공적으로 적용되었습니다! ({len(df_temp)}행, {len(df_temp.columns)}열)")
                        st.balloons()
                        
                except pd.errors.ParserError as e:
                    st.error(f"❌ CSV 파싱 오류: {str(e)}\n\n데이터 형식을 확인해주세요.")
                except Exception as e:
                    st.error(f"❌ 데이터 처리 오류: {str(e)}")
    
    st.markdown("---")
    
    # ============================================
    # 데이터 필터링 섹션 (NEW!)
    # ============================================
    if st.session_state.df is not None:
        st.header("🔍 데이터 필터링")
        
        with st.expander("필터 설정", expanded=False):
            df = st.session_state.df
            numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
            
            if len(numeric_cols) > 0:
                filter_col = st.selectbox(
                    "필터링할 컬럼",
                    options=numeric_cols,
                    key="filter_column"
                )
                
                if filter_col:
                    col_min = float(df[filter_col].min())
                    col_max = float(df[filter_col].max())
                    
                    filter_range = st.slider(
                        f"{filter_col} 범위 선택",
                        min_value=col_min,
                        max_value=col_max,
                        value=(col_min, col_max),
                        key="filter_range"
                    )
                    
                    if st.button("✅ 필터 적용", key="apply_filter"):
                        df_filtered = df[(df[filter_col] >= filter_range[0]) & (df[filter_col] <= filter_range[1])]
                        st.session_state.df_filtered = df_filtered
                        st.success(f"✅ 필터 적용 완료! ({len(df_filtered)}개 데이터 선택)")
                    
                    if st.button("🔄 필터 초기화", key="reset_filter"):
                        st.session_state.df_filtered = None
                        st.success("✅ 필터가 초기화되었습니다!")
            else:
                st.info("숫자형 컬럼이 없어서 필터링할 수 없습니다.")
        
        st.markdown("---")
    
    # 그래프 설정
    st.header("⚙️ 그래프 설정")
    
    chart_type = st.selectbox(
        "📊 그래프 유형",
        options=['산점도 (Scatter)', '선 그래프 (Line)', '막대 그래프 (Bar)', '영역 그래프 (Area)'],
        index=0,
        help="데이터를 표현할 그래프 유형을 선택하세요"
    )
    
    # 회귀 분석 유형 선택 (NEW!)
    if chart_type in ['산점도 (Scatter)', '선 그래프 (Line)']:
        regression_type = st.selectbox(
            "📈 회귀 분석 유형",
            options=['선형 (1차)', '다항식 (2차)', '다항식 (3차)', '없음'],
            index=0,
            help="회귀선 유형을 선택하세요"
        )
    else:
        regression_type = '없음'
    
    with st.expander("🎚️ 축 상세 설정", expanded=False):
        st.markdown("**X축 설정**")
        col_x1, col_x2 = st.columns(2)
        with col_x1:
            x_min = st.number_input("X 최소값", value=None, format="%.2f", help="비워두면 자동 설정")
            x_max = st.number_input("X 최대값", value=None, format="%.2f", help="비워두면 자동 설정")
        with col_x2:
            x_dtick = st.number_input("X 눈금 간격", value=None, format="%.2f", help="비워두면 자동 설정", min_value=0.0)
        
        st.markdown("---")
        st.markdown("**Y축 설정**")
        col_y1, col_y2 = st.columns(2)
        with col_y1:
            y_min = st.number_input("Y 최소값", value=None, format="%.2f", help="비워두면 자동 설정")
            y_max = st.number_input("Y 최대값", value=None, format="%.2f", help="비워두면 자동 설정")
        with col_y2:
            y_dtick = st.number_input("Y 눈금 간격", value=None, format="%.2f", help="비워두면 자동 설정", min_value=0.0)

# 메인 컨텐츠
if st.session_state.df is not None:
    # 필터된 데이터 사용 여부 확인
    if st.session_state.df_filtered is not None:
        df = st.session_state.df_filtered
        df_calc = df.copy()
        df_calc.columns = [st.session_state.column_mapping.get(col, col) for col in df.columns]
        filter_status = f"🔍 필터 적용됨 ({len(df)}개 / {len(st.session_state.df)}개)"
    else:
        df = st.session_state.df
        df_calc = st.session_state.df_calc
        filter_status = ""
    
    column_mapping = st.session_state.column_mapping
    clean_to_original = st.session_state.clean_to_original
    
    # 데이터 미리보기
    with st.expander("📋 데이터 미리보기", expanded=True):
        col1, col2 = st.columns([3, 1])
        
        with col1:
            st.dataframe(df.head(10), use_container_width=True)
            status_text = f"총 **{len(df)}**개의 데이터 포인트 | 변수: **{len(df.columns)}**개"
            if filter_status:
                status_text += f" | {filter_status}"
            st.info(status_text)
        
        with col2:
            # CSV 다운로드 버튼 (NEW!)
            csv = df.to_csv(index=False).encode('utf-8-sig')  # UTF-8 BOM for Excel compatibility
            st.download_button(
                label="📥 CSV 다운로드",
                data=csv,
                file_name=f"data_{pd.Timestamp.now().strftime('%Y%m%d_%H%M%S')}.csv",
                mime="text/csv",
                help="현재 데이터를 CSV 파일로 다운로드합니다 (계산된 변수 포함)",
                use_container_width=True
            )
    
    # 수식 계산기
    st.markdown("---")
    with st.expander("🛠 새로운 변수 만들기 (수식 계산기)", expanded=False):
        st.markdown("""
        **물리량을 계산하여 새로운 변수를 추가할 수 있습니다.**
        
        #### 📌 한글/영문 모두 사용 가능합니다!
        
        **예시:**
        - 변수명: `저항`, 수식: `전압 / 전류`, 단위: `Ω`
        - 변수명: `운동에너지`, 수식: `0.5 * 질량 * 속도 ** 2`, 단위: `J`
        """)
        
        st.markdown("### 📝 현재 사용 가능한 변수:")
        
        if len(column_mapping) > 0:
            mapping_data = []
            for original, clean in column_mapping.items():
                if original != clean:
                    mapping_data.append({"원본 컬럼명": original, "➡️ 계산용 이름": clean})
                else:
                    mapping_data.append({"원본 컬럼명": original, "➡️ 계산용 이름": original})
            
            mapping_df = pd.DataFrame(mapping_data)
            st.dataframe(mapping_df, use_container_width=True, hide_index=True)
            
            st.success("💡 **수식 작성 시**: 오른쪽의 '계산용 이름'을 사용하세요!")
        
        calc_columns = list(clean_to_original.keys())
        calc_display = ", ".join([f"`{col}`" for col in calc_columns])
        st.markdown(f"**계산용 이름 목록**: {calc_display}")
        
        col1, col2, col3 = st.columns([2, 3, 1])
        
        with col1:
            new_var_name = st.text_input(
                "새 변수 이름",
                placeholder="예: 가속도",
                help="한글/영문 모두 사용 가능합니다.",
                key="new_var_name_input"
            )
        
        with col2:
            formula = st.text_input(
                "계산 수식",
                placeholder="예: 속도 / 시간",
                help="위의 '계산용 이름'을 사용하세요.",
                key="formula_input"
            )
        
        with col3:
            unit = st.text_input(
                "단위 (선택)",
                placeholder="예: m/s²",
                help="단위를 입력하면 변수명(단위) 형식으로 저장됩니다",
                key="unit_input"
            )
        
        if st.button("➕ 변수 추가하기", type="primary", key="add_variable_btn"):
            if not new_var_name:
                st.error("⚠️ 변수 이름을 입력해주세요.")
            elif not formula:
                st.error("⚠️ 계산 수식을 입력해주세요.")
            else:
                if unit and unit.strip():
                    final_col_name = f"{new_var_name}({unit.strip()})"
                else:
                    final_col_name = new_var_name
                
                if final_col_name in st.session_state.df.columns:
                    st.warning(f"⚠️ '{final_col_name}' 변수가 이미 존재합니다.")
                else:
                    try:
                        new_column_data = st.session_state.df_calc.eval(formula)
                        
                        st.session_state.df[final_col_name] = new_column_data
                        
                        clean_new_name = clean_column_name(final_col_name)
                        if clean_new_name in st.session_state.df_calc.columns:
                            counter = 1
                            while f"{clean_new_name}_{counter}" in st.session_state.df_calc.columns:
                                counter += 1
                            clean_new_name = f"{clean_new_name}_{counter}"
                        
                        st.session_state.df_calc[clean_new_name] = new_column_data
                        st.session_state.column_mapping[final_col_name] = clean_new_name
                        st.session_state.clean_to_original[clean_new_name] = final_col_name
                        
                        # 필터링된 데이터에도 추가
                        if st.session_state.df_filtered is not None:
                            st.session_state.df_filtered[final_col_name] = new_column_data[:len(st.session_state.df_filtered)]
                        
                        st.success(f"✅ **'{final_col_name}'** 변수가 성공적으로 추가되었습니다!")
                        st.balloons()
                        
                        preview_cols = list(st.session_state.df.columns[-min(4, len(st.session_state.df.columns)):])
                        preview_df = st.session_state.df[preview_cols].head(5)
                        st.dataframe(preview_df, use_container_width=True)
                        
                    except ZeroDivisionError:
                        st.error("❌ 0으로 나누기 오류가 발생했습니다.")
                    except KeyError as e:
                        st.error(f"❌ 변수명 오류: {str(e)}\n\n'계산용 이름' 목록의 변수명을 정확히 입력하세요.")
                    except Exception as e:
                        st.error(f"❌ 수식 계산 중 오류: {str(e)}")
    
    st.markdown("---")
    
    # 숫자형 컬럼만 필터링
    numeric_columns = df.select_dtypes(include=[np.number]).columns.tolist()
    
    if len(numeric_columns) < 2:
        st.error("⚠️ 최소 2개 이상의 숫자형 컬럼이 필요합니다.")
    else:
        st.markdown("## 🎯 축 설정")
        col1, col2 = st.columns(2)
        
        with col1:
            x_column = st.selectbox(
                "📌 X축 변수 선택",
                options=numeric_columns,
                index=0,
                help="독립 변수를 선택하세요"
            )
        
        with col2:
            y_column = st.selectbox(
                "📌 Y축 변수 선택",
                options=numeric_columns,
                index=min(1, len(numeric_columns)-1),
                help="종속 변수를 선택하세요"
            )
        
        if x_column and y_column:
            plot_data = df[[x_column, y_column]].dropna()
            
            if len(plot_data) < 2:
                st.error("⚠️ 유효한 데이터가 부족합니다 (최소 2개 필요).")
            else:
                # 회귀 분석 계산
                show_regression = regression_type != '없음'
                
                if show_regression:
                    try:
                        X = plot_data[x_column].values.reshape(-1, 1)
                        y = plot_data[y_column].values
                        
                        if regression_type == '선형 (1차)':
                            model = LinearRegression()
                            model.fit(X, y)
                            y_pred = model.predict(X)
                            slope = model.coef_[0]
                            intercept = model.intercept_
                            degree = 1
                        else:
                            # 다항 회귀
                            degree = 2 if regression_type == '다항식 (2차)' else 3
                            poly = PolynomialFeatures(degree=degree)
                            X_poly = poly.fit_transform(X)
                            model = LinearRegression()
                            model.fit(X_poly, y)
                            y_pred = model.predict(X_poly)
                            coefficients = model.coef_
                            intercept = model.intercept_
                        
                        r_squared = r2_score(y, y_pred)
                        
                    except Exception as e:
                        st.warning(f"⚠️ 회귀 분석 중 오류: {str(e)}")
                        show_regression = False
                
                # 그래프 생성
                st.markdown("## 📈 분석 결과")
                
                fig = go.Figure()
                colors = ['#4CAF50', '#81C784', '#66BB6A', '#43A047', '#2E7D32', '#1B5E20']
                
                # 그래프 유형에 따른 트레이스 추가
                if chart_type == '산점도 (Scatter)':
                    fig.add_trace(go.Scatter(
                        x=plot_data[x_column], y=plot_data[y_column],
                        mode='markers', name='실험 데이터',
                        marker=dict(size=10, color='#4CAF50', line=dict(width=1, color='white')),
                        hovertemplate=f'<b>{x_column}</b>: %{{x:.2f}}<br><b>{y_column}</b>: %{{y:.2f}}<extra></extra>'
                    ))
                
                elif chart_type == '선 그래프 (Line)':
                    fig.add_trace(go.Scatter(
                        x=plot_data[x_column], y=plot_data[y_column],
                        mode='lines+markers', name='실험 데이터',
                        line=dict(color='#4CAF50', width=2),
                        marker=dict(size=6, color='#4CAF50'),
                        hovertemplate=f'<b>{x_column}</b>: %{{x:.2f}}<br><b>{y_column}</b>: %{{y:.2f}}<extra></extra>'
                    ))
                
                elif chart_type == '막대 그래프 (Bar)':
                    n_points = len(plot_data)
                    bar_colors = [colors[i % len(colors)] for i in range(n_points)]
                    fig.add_trace(go.Bar(
                        x=plot_data[x_column], y=plot_data[y_column],
                        name='실험 데이터',
                        marker=dict(color=bar_colors, line=dict(color='white', width=1)),
                        hovertemplate=f'<b>{x_column}</b>: %{{x:.2f}}<br><b>{y_column}</b>: %{{y:.2f}}<extra></extra>'
                    ))
                
                elif chart_type == '영역 그래프 (Area)':
                    sorted_data = plot_data.sort_values(by=x_column)
                    fig.add_trace(go.Scatter(
                        x=sorted_data[x_column], y=sorted_data[y_column],
                        mode='lines', name='실험 데이터',
                        fill='tozeroy', fillcolor='rgba(76, 175, 80, 0.3)',
                        line=dict(color='#4CAF50', width=2),
                        hovertemplate=f'<b>{x_column}</b>: %{{x:.2f}}<br><b>{y_column}</b>: %{{y:.2f}}<extra></extra>'
                    ))
                
                # 회귀선 추가
                if show_regression:
                    x_range = np.linspace(plot_data[x_column].min(), plot_data[x_column].max(), 100).reshape(-1, 1)
                    
                    if regression_type == '선형 (1차)':
                        y_range = slope * x_range.flatten() + intercept
                        line_name = f'선형 회귀 (R²={r_squared:.4f})'
                    else:
                        poly = PolynomialFeatures(degree=degree)
                        x_range_poly = poly.fit_transform(x_range)
                        y_range = model.predict(x_range_poly)
                        line_name = f'{degree}차 다항 회귀 (R²={r_squared:.4f})'
                    
                    fig.add_trace(go.Scatter(
                        x=x_range.flatten(), y=y_range,
                        mode='lines', name=line_name,
                        line=dict(color='#FF6B6B', width=3, dash='dash')
                    ))
                
                # 레이아웃 설정
                fig.update_layout(
                    title=f'{y_column} vs {x_column}',
                    xaxis_title=x_column, yaxis_title=y_column,
                    hovermode='closest', height=600,
                    plot_bgcolor='rgba(248, 249, 255, 0.8)',
                    paper_bgcolor='white',
                    font=dict(family="Arial, sans-serif", size=12, color='#000000'),
                    showlegend=True,
                    legend=dict(
                        yanchor="top", y=0.99, xanchor="left", x=0.01,
                        bgcolor="rgba(255, 255, 255, 0.8)",
                        bordercolor="#4CAF50", borderwidth=1
                    )
                )
                
                # 축 범위 및 간격 설정
                xaxis_config = dict(showgrid=True, gridwidth=1, gridcolor='lightgray')
                yaxis_config = dict(showgrid=True, gridwidth=1, gridcolor='lightgray')
                
                if x_min is not None and x_max is not None:
                    xaxis_config['range'] = [x_min, x_max]
                if x_dtick is not None and x_dtick > 0:
                    xaxis_config['dtick'] = x_dtick
                
                if y_min is not None and y_max is not None:
                    yaxis_config['range'] = [y_min, y_max]
                if y_dtick is not None and y_dtick > 0:
                    yaxis_config['dtick'] = y_dtick
                
                fig.update_xaxes(**xaxis_config)
                fig.update_yaxes(**yaxis_config)
                
                st.plotly_chart(fig, use_container_width=True)
                
                # Plotly 다운로드 안내
                st.info("💡 **그래프 이미지 저장**: 그래프 위에 마우스를 올리면 우측 상단에 📷 다운로드 버튼이 나타납니다!")
                
                # 통계 결과 표시
                if show_regression:
                    st.markdown("## 📊 회귀 분석 결과")
                    
                    if regression_type == '선형 (1차)':
                        col1, col2, col3 = st.columns(3)
                        
                        with col1:
                            st.markdown(f"""
                            <div class="stat-box">
                                <div class="stat-label">기울기 (Slope)</div>
                                <div class="stat-value">{slope:.6f}</div>
                            </div>
                            """, unsafe_allow_html=True)
                        
                        with col2:
                            st.markdown(f"""
                            <div class="stat-box">
                                <div class="stat-label">절편 (Intercept)</div>
                                <div class="stat-value">{intercept:.6f}</div>
                            </div>
                            """, unsafe_allow_html=True)
                        
                        with col3:
                            st.markdown(f"""
                            <div class="stat-box">
                                <div class="stat-label">결정계수 (R²)</div>
                                <div class="stat-value">{r_squared:.6f}</div>
                            </div>
                            """, unsafe_allow_html=True)
                        
                        st.markdown("### 📐 회귀 방정식")
                        if intercept >= 0:
                            equation = f"**y = {slope:.6f}x + {intercept:.6f}**"
                        else:
                            equation = f"**y = {slope:.6f}x - {abs(intercept):.6f}**"
                        st.info(equation)
                    
                    else:
                        # 다항 회귀
                        col1, col2 = st.columns(2)
                        
                        with col1:
                            st.markdown(f"""
                            <div class="stat-box">
                                <div class="stat-label">차수 (Degree)</div>
                                <div class="stat-value">{degree}</div>
                            </div>
                            """, unsafe_allow_html=True)
                        
                        with col2:
                            st.markdown(f"""
                            <div class="stat-box">
                                <div class="stat-label">결정계수 (R²)</div>
                                <div class="stat-value">{r_squared:.6f}</div>
                            </div>
                            """, unsafe_allow_html=True)
                        
                        st.markdown("### 📐 회귀 방정식")
                        
                        # 계수 표시
                        if degree == 2:
                            equation = f"**y = {coefficients[2]:.6f}x² + {coefficients[1]:.6f}x + {intercept:.6f}**"
                        else:  # degree == 3
                            equation = f"**y = {coefficients[3]:.6f}x³ + {coefficients[2]:.6f}x² + {coefficients[1]:.6f}x + {intercept:.6f}**"
                        
                        st.info(equation)
                    
                    st.markdown("### 💡 분석 해석")
                    if r_squared > 0.9:
                        interpretation = "🟢 **매우 강한 관계**: 데이터가 모델에 매우 잘 맞습니다."
                    elif r_squared > 0.7:
                        interpretation = "🟡 **강한 관계**: 데이터가 모델에 잘 맞습니다."
                    elif r_squared > 0.5:
                        interpretation = "🟠 **중간 정도의 관계**: 모델이 어느 정도 적합합니다."
                    else:
                        interpretation = "🔴 **약한 관계**: 모델이 데이터를 충분히 설명하지 못합니다."
                    st.markdown(interpretation)

else:
    # 파일이 업로드되지 않았을 때
    st.markdown('<div class="upload-section">', unsafe_allow_html=True)
    st.markdown("""
    ### 👋 시작하기
    
    왼쪽 사이드바에서 **CSV 파일을 업로드**하거나 **데이터를 직접 붙여넣어** 시작하세요.
    
    #### 📝 예시 데이터 형식:
    ```
    시간(s),속도(m/s)
    0,0
    1,9.8
    2,19.6
    3,29.4
    ```
    
    ## ✨ 주요 기능
    
    ### 📁 데이터 입력
    - 📂 **파일 업로드**: CSV 파일 직접 업로드
    - ✍️ **직접 붙여넣기**: Excel 데이터 복사-붙여넣기
    
    ### 🛠️ 수식 계산기
    - 한글/영문 변수명 지원
    - 단위 자동 포함
    - 세션 상태 기반 (변수 영구 저장)
    
    ### 📊 고급 분석
    - 4가지 그래프 유형
    - 선형 & 다항 회귀 (1차, 2차, 3차)
    - 데이터 필터링
    - CSV 다운로드
    - 그래프 이미지 저장
    """)
    st.markdown('</div>', unsafe_allow_html=True)
    
    st.markdown("---")
    st.markdown("""
    <div style="text-align: center; color: #666; padding: 1rem;">
        Made with ❤️ for Physics Students | Powered by Streamlit & Plotly
    </div>
    """, unsafe_allow_html=True)
