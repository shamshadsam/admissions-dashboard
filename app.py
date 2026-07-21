# app.py
# Run with: streamlit run app.py
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import streamlit as st
from datetime import datetime
import os

st.set_page_config(
    page_title="Admissions Funnel Dashboard",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ============================================
# DARK MODE CSS - Sleek Professional Dark Theme
# ============================================
st.markdown("""
    <style>
        /* ===== GLOBAL DARK THEME ===== */
        .stApp {
            background-color: #0a0e17 !important;
        }
        .main {
            background-color: #0a0e17 !important;
            padding: 0 15px;
        }
        
        /* Scrollbar */
        ::-webkit-scrollbar {
            width: 6px;
            height: 6px;
        }
        ::-webkit-scrollbar-track {
            background: #0a0e17;
        }
        ::-webkit-scrollbar-thumb {
            background: #2d3748;
            border-radius: 3px;
        }
        ::-webkit-scrollbar-thumb:hover {
            background: #4a5568;
        }
        
        /* ===== MAIN TITLE ===== */
        .main-title {
            font-size: 36px !important;
            font-weight: 700 !important;
            color: #ffffff !important;
            margin-bottom: 2px !important;
            letter-spacing: -0.5px;
        }
        .main-title .highlight {
            color: #63b3ed !important;
        }
        
        .sub-title {
            font-size: 16px !important;
            color: #a0aec0 !important;
            margin-top: 0 !important;
            font-weight: 400 !important;
        }
        .sub-title strong {
            color: #63b3ed !important;
            font-weight: 600 !important;
        }
        
        /* ===== SECTION HEADERS ===== */
        .section-header {
            font-size: 22px !important;
            font-weight: 600 !important;
            color: #ffffff !important;
            margin: 30px 0 15px 0 !important;
            padding-bottom: 10px !important;
            border-bottom: 2px solid #2d3748 !important;
            letter-spacing: -0.3px;
        }
        .section-header .icon {
            margin-right: 8px;
        }
        
        .subsection-header {
            font-size: 16px !important;
            font-weight: 600 !important;
            color: #e2e8f0 !important;
            margin: 15px 0 10px 0 !important;
        }
        
        /* ===== METRIC CARDS - Dark ===== */
        .metric-card {
            background: #141c2b;
            padding: 18px 12px;
            border-radius: 12px;
            box-shadow: 0 4px 20px rgba(0,0,0,0.3);
            text-align: center;
            margin: 4px 0;
            border: 1px solid #1a2332;
            transition: all 0.3s ease;
        }
        .metric-card:hover {
            border-color: #2d3748;
            box-shadow: 0 6px 30px rgba(0,0,0,0.4);
            transform: translateY(-2px);
        }
        .metric-card .value {
            font-size: 28px;
            font-weight: 700;
            color: #ffffff;
        }
        .metric-card .label {
            font-size: 12px;
            color: #a0aec0;
            margin-top: 4px;
            text-transform: uppercase;
            letter-spacing: 0.5px;
            font-weight: 500;
        }
        .metric-card .delta {
            font-size: 12px;
            color: #48bb78;
            margin-top: 2px;
        }
        
        /* Colored accents for metric values */
        .value-purple { color: #b794f4 !important; }
        .value-green { color: #68d391 !important; }
        .value-red { color: #fc8181 !important; }
        .value-yellow { color: #f6ad55 !important; }
        .value-blue { color: #63b3ed !important; }
        
        /* ===== EXECUTIVE SUMMARY BOXES - Dark ===== */
        .exec-box {
            padding: 16px 18px;
            border-radius: 12px;
            border: 1px solid #1a2332;
            margin: 4px 0;
            background: #141c2b;
        }
        .exec-box h4 {
            font-size: 14px !important;
            font-weight: 600 !important;
            margin-bottom: 6px !important;
            color: #ffffff !important;
        }
        .exec-box ul {
            padding-left: 18px !important;
            margin: 0 !important;
        }
        .exec-box li {
            font-size: 13px !important;
            margin: 3px 0 !important;
            color: #cbd5e0 !important;
        }
        .exec-box li b {
            color: #63b3ed !important;
            font-weight: 600 !important;
        }
        
        .exec-success { border-left: 3px solid #48bb78; }
        .exec-warning { border-left: 3px solid #f6ad55; }
        .exec-info { border-left: 3px solid #63b3ed; }
        
        /* ===== DROP CARDS - Dark ===== */
        .drop-card {
            padding: 10px 14px;
            border-radius: 8px;
            margin: 5px 0;
            border: 1px solid #1a2332;
            background: #141c2b;
            font-size: 13px;
            color: #cbd5e0;
        }
        .drop-card b {
            color: #ffffff;
            font-weight: 600;
        }
        .drop-card-high { border-left: 3px solid #fc8181; }
        .drop-card-medium { border-left: 3px solid #f6ad55; }
        .drop-card-low { border-left: 3px solid #48bb78; }
        
        /* ===== INSIGHT CARDS - Dark ===== */
        .insight-card {
            padding: 10px 16px;
            border-radius: 8px;
            margin: 6px 0;
            background: #141c2b;
            border: 1px solid #1a2332;
            font-size: 13px;
            color: #cbd5e0;
        }
        .insight-card b {
            color: #63b3ed;
            font-weight: 600;
        }
        .insight-warning {
            border-color: #f6ad55;
            background: #1a1a0e;
        }
        .insight-warning b {
            color: #f6ad55;
        }
        .insight-success {
            border-color: #48bb78;
            background: #0e1a12;
        }
        .insight-success b {
            color: #48bb78;
        }
        
        /* ===== RECOMMENDATION CARDS - Dark ===== */
        .rec-card {
            padding: 8px 14px;
            border-radius: 8px;
            margin: 4px 0;
            background: #0e1a2b;
            border: 1px solid #1a2a3a;
            font-size: 13px;
            color: #63b3ed;
        }
        .rec-card b {
            color: #63b3ed;
            font-weight: 600;
        }
        
        /* ===== GENERAL TEXT - Dark ===== */
        .stMarkdown, .stMarkdown p, .stMarkdown li {
            color: #cbd5e0 !important;
            font-size: 14px !important;
            line-height: 1.6 !important;
        }
        
        .stTitle, .stHeader, .stSubheader {
            color: #ffffff !important;
        }
        
        .stMetric label, .stMetric .label {
            color: #a0aec0 !important;
        }
        .stMetric .value {
            color: #ffffff !important;
        }
        
        .stCaption {
            color: #4a5568 !important;
        }
        
        /* ===== DIVIDER ===== */
        hr {
            border: none !important;
            height: 1px !important;
            background: linear-gradient(90deg, #1a2332 0%, #2d3748 50%, #1a2332 100%) !important;
            margin: 25px 0 !important;
        }
        
        /* ===== DATAFRAME - Dark ===== */
        .dataframe {
            color: #cbd5e0 !important;
            background-color: #0a0e17 !important;
        }
        .dataframe th {
            background: #141c2b !important;
            color: #ffffff !important;
            font-weight: 600 !important;
            border-bottom: 2px solid #2d3748 !important;
            padding: 10px 12px !important;
        }
        .dataframe td {
            color: #cbd5e0 !important;
            background-color: #0a0e17 !important;
            padding: 8px 12px !important;
            border-bottom: 1px solid #1a2332 !important;
        }
        .dataframe tr:hover td {
            background-color: #141c2b !important;
        }
        
        /* ===== SIDEBAR - Dark ===== */
        .sidebar .sidebar-content {
            background-color: #0a0e17 !important;
        }
        .sidebar .sidebar-content * {
            color: #cbd5e0 !important;
        }
        .sidebar .sidebar-content .stSelectbox label,
        .sidebar .sidebar-content .stMultiSelect label {
            color: #a0aec0 !important;
        }
        
        /* ===== EXPANDER / TOGGLE - Dark ===== */
        .streamlit-expanderHeader {
            font-size: 14px !important;
            font-weight: 600 !important;
            color: #e2e8f0 !important;
            background-color: #141c2b !important;
            border-radius: 8px !important;
            border: 1px solid #1a2332 !important;
            padding: 8px 14px !important;
        }
        .streamlit-expanderHeader:hover {
            background-color: #1a2332 !important;
        }
        .streamlit-expanderContent {
            background-color: #0a0e17 !important;
            border: 1px solid #1a2332 !important;
            border-top: none !important;
            border-radius: 0 0 8px 8px !important;
            padding: 12px !important;
        }
        
        /* ===== TABS - Dark ===== */
        .stTabs [data-baseweb="tab-list"] {
            gap: 4px;
        }
        .stTabs [data-baseweb="tab"] {
            color: #a0aec0 !important;
            font-weight: 500 !important;
            background-color: #141c2b !important;
            border-radius: 6px 6px 0 0 !important;
            padding: 8px 16px !important;
            font-size: 13px !important;
            border: 1px solid #1a2332 !important;
            border-bottom: none !important;
        }
        .stTabs [data-baseweb="tab"][aria-selected="true"] {
            background-color: #1a2332 !important;
            color: #63b3ed !important;
            border-bottom: 2px solid #63b3ed !important;
        }
        
        /* ===== BUTTONS - Dark ===== */
        .stButton button {
            background: #2b6cb0 !important;
            color: white !important;
            border: none !important;
            border-radius: 6px !important;
            padding: 8px 20px !important;
            font-weight: 500 !important;
            font-size: 13px !important;
            transition: all 0.3s ease;
        }
        .stButton button:hover {
            background: #3182ce !important;
            box-shadow: 0 4px 20px rgba(43, 108, 176, 0.3) !important;
        }
        
        .stDownloadButton button {
            background: #276749 !important;
            color: white !important;
            border: none !important;
            border-radius: 6px !important;
            padding: 8px 20px !important;
            font-weight: 500 !important;
            font-size: 13px !important;
        }
        .stDownloadButton button:hover {
            background: #2f855a !important;
            box-shadow: 0 4px 20px rgba(56, 161, 105, 0.3) !important;
        }
        
        /* ===== MULTISELECT / DROPDOWN - Dark ===== */
        .stSelectbox label, .stMultiSelect label {
            color: #a0aec0 !important;
            font-weight: 500 !important;
            font-size: 13px !important;
        }
        .stSelectbox div, .stMultiSelect div {
            color: #cbd5e0 !important;
            background-color: #141c2b !important;
        }
        
        /* ===== ALERT - Dark ===== */
        .stAlert {
            background-color: #141c2b !important;
            color: #cbd5e0 !important;
            border-left: 3px solid #63b3ed !important;
        }
        .stAlert p {
            color: #cbd5e0 !important;
        }
        
        /* ===== INFO NOTE ===== */
        .info-note {
            background: #141c2b;
            padding: 10px 14px;
            border-radius: 8px;
            border: 1px solid #1a2332;
            color: #a0aec0;
            font-size: 13px;
        }
        
        /* ===== SIDEBAR HEADER ===== */
        .sidebar .sidebar-content .stSidebarHeader {
            color: #ffffff !important;
        }
        
        /* ===== FILE UPLOADER ===== */
        .stFileUploader {
            background-color: #141c2b !important;
            border: 2px dashed #2d3748 !important;
            border-radius: 8px !important;
        }
        .stFileUploader:hover {
            border-color: #63b3ed !important;
        }
        
        /* ===== SUCCESS MESSAGE ===== */
        .stSuccess {
            background-color: #0e1a12 !important;
            color: #48bb78 !important;
            border-color: #48bb78 !important;
        }
        
        /* ===== CHART CONTAINERS ===== */
        .plotly-container {
            background-color: transparent !important;
        }
    </style>
""", unsafe_allow_html=True)

# ---------- Load Data ----------
st.sidebar.header("📤 Data Source")

uploaded = st.sidebar.file_uploader("Upload Excel file", type=["xlsx"])

@st.cache_data
def load_data(file):
    return pd.read_excel(file, sheet_name="Sheet1")

df = None

if uploaded is not None:
    df = load_data(uploaded)
    st.sidebar.success("✅ File uploaded successfully!")
else:
    possible_files = ["Assignment_2.xlsx", "assignment_2.xlsx", "Assignment 2.xlsx", "data.xlsx"]
    for filename in possible_files:
        if os.path.exists(filename):
            try:
                df = load_data(filename)
                st.sidebar.success(f"✅ Loaded: {filename}")
                break
            except:
                continue

if df is None:
    st.info("""
    ### 📂 No data loaded
    
    **Option 1:** Upload your Excel file using the file uploader in the sidebar.
    
    **Option 2:** Place your file in this folder and name it `Assignment_2.xlsx`
    """)
    st.stop()

# ---------- Data Cleaning ----------
def clean_data(df):
    df_clean = df.copy()
    
    date_cols = ['Registration Date', 'D.O.B', 'Calling Date', 'Test taken date', 
                 'Interview Date', 'Admission Letter Date', 'Enrollment Date', 
                 'Reg Date', 'Confiirmation Date']
    for col in date_cols:
        if col in df_clean.columns:
            df_clean[col] = pd.to_datetime(df_clean[col], errors='coerce')
    
    if 'Days' in df_clean.columns:
        df_clean['Days'] = pd.to_numeric(df_clean['Days'], errors='coerce')
    
    df_clean['Is_Confirmed'] = df_clean['Status'].apply(
        lambda x: 1 if x == 'Confirmed' else 0 if pd.notna(x) else 0
    )
    df_clean['Status_Clean'] = df_clean['Status'].fillna('Pending')
    
    # Fix Test, Interview, Admission Letter columns
    if 'Test' in df_clean.columns:
        df_clean['Test_Clean'] = df_clean['Test'].fillna('No')
        df_clean['Test_Clean'] = df_clean['Test_Clean'].apply(lambda x: 'Yes' if x == 'Yes' else 'No')
    
    if 'Interview' in df_clean.columns:
        df_clean['Interview_Clean'] = df_clean['Interview'].fillna('No')
        df_clean['Interview_Clean'] = df_clean['Interview_Clean'].apply(lambda x: 'Yes' if x == 'Yes' else 'No')
    
    if 'Admission Letter' in df_clean.columns:
        df_clean['Letter_Clean'] = df_clean['Admission Letter'].fillna('No')
        df_clean['Letter_Clean'] = df_clean['Letter_Clean'].apply(lambda x: 'Yes' if x == 'Yes' else 'No')
    
    return df_clean

df = clean_data(df)

# ---------- Helper Functions ----------
def conversion_by(data, col, min_samples=1):
    if col not in data.columns:
        return pd.DataFrame()
    
    result = data[data[col].notna()].groupby(col).agg(
        Total=('Is_Confirmed', 'count'),
        Confirmed=('Is_Confirmed', 'sum')
    ).reset_index()
    
    result['Dropped'] = result['Total'] - result['Confirmed']
    result['Conversion_Rate'] = (result['Confirmed'] / result['Total'] * 100).round(1)
    result = result[result['Total'] >= min_samples]
    return result.sort_values('Conversion_Rate', ascending=False)

def categorize_reason(row):
    text = f"{row.get('Coach Reason','')} {row.get('Coach Remarks','')}".lower()
    if pd.isna(text) or text.strip() in ("", "nan nan"):
        return "Unspecified"
    if any(k in text for k in ["location", "relocate", "shift to noida", "not allowing"]):
        return "Location / Relocation"
    if any(k in text for k in ["financial", "loan rejected", "loan approved", "fee"]):
        return "Financial / Loan"
    if any(k in text for k in ["another college", "govt college", "government"]):
        return "Lost to Competitor"
    if any(k in text for k in ["no response", "not picking", "not available"]):
        return "Non-Responsive Lead"
    if any(k in text for k in ["medical", "expired", "not well", "hospital", "health"]):
        return "Personal / Medical"
    if any(k in text for k in ["industry changed", "different course", "engineering"]):
        return "Changed Industry/Course"
    return "Other"

# ---------- Sidebar Filters ----------
st.sidebar.header("🔍 Filters")

available_teams = sorted(df["Team"].dropna().unique()) if "Team" in df.columns else []
available_schools = sorted(df["School"].dropna().unique()) if "School" in df.columns else []
available_programmes = sorted(df["Programe"].dropna().unique()) if "Programe" in df.columns else []

teams = st.sidebar.multiselect("Team", available_teams) if available_teams else []
schools = st.sidebar.multiselect("School", available_schools) if available_schools else []
programme = st.sidebar.multiselect("Programme", available_programmes) if available_programmes else []
status_filter = st.sidebar.multiselect("Status", ["Confirmed", "Dropped", "Pending"])

f = df.copy()
if teams:
    f = f[f["Team"].isin(teams)]
if schools:
    f = f[f["School"].isin(schools)]
if programme:
    f = f[f["Programe"].isin(programme)]
if status_filter:
    f = f[f["Status_Clean"].isin(status_filter)]

# ---------- CALCULATE METRICS ----------
total_apps = len(f)
confirmed_count = (f["Status"] == "Confirmed").sum() if "Status" in f.columns else 0
dropped_count = (f["Status"] == "Dropped").sum() if "Status" in f.columns else 0
pending_count = f["Status"].isna().sum() if "Status" in f.columns else 0
conv_rate = round(confirmed_count / (confirmed_count + dropped_count) * 100, 1) if (confirmed_count + dropped_count) > 0 else 0
avg_days = round(f.loc[f["Status"] == "Confirmed", "Days"].mean(), 1) if "Days" in f.columns and confirmed_count > 0 else 0

# Funnel counts
reg_count = len(f)
test_count = f['Test taken date'].notna().sum() if 'Test taken date' in f.columns else 0
interview_count = f['Interview Date'].notna().sum() if 'Interview Date' in f.columns else 0
letter_count = f['Admission Letter Date'].notna().sum() if 'Admission Letter Date' in f.columns else 0

test_yes = len(f[f['Test_Clean'] == 'Yes']) if 'Test_Clean' in f.columns else 0
interview_yes = len(f[f['Interview_Clean'] == 'Yes']) if 'Interview_Clean' in f.columns else 0
letter_yes = len(f[f['Letter_Clean'] == 'Yes']) if 'Letter_Clean' in f.columns else 0

# ============================================
# HEADER
# ============================================
st.markdown("""
    <div style="margin-bottom: 10px;">
        <h1 class="main-title">🎓 <span class="highlight">Admissions Funnel Dashboard</span></h1>
        <p class="sub-title">
            Analyzing <strong>{}</strong> applications · 
            <strong>{}</strong> schools · 
            <strong>{}</strong> teams
        </p>
    </div>
""".format(
    total_apps,
    len(f['School'].unique()) if 'School' in f.columns else 0,
    len(f['Team'].unique()) if 'Team' in f.columns else 0
), unsafe_allow_html=True)

st.divider()

# ============================================
# SECTION 1: TOP KPIs
# ============================================
st.markdown('<h2 class="section-header"><span class="icon">📊</span> Executive Summary</h2>', unsafe_allow_html=True)

col1, col2, col3, col4, col5 = st.columns(5)

with col1:
    st.markdown(f"""
    <div class="metric-card">
        <div class="value value-purple">📝 {total_apps}</div>
        <div class="label">Total Applications</div>
    </div>
    """, unsafe_allow_html=True)

with col2:
    st.markdown(f"""
    <div class="metric-card">
        <div class="value value-green">✅ {confirmed_count}</div>
        <div class="label">Confirmed</div>
    </div>
    """, unsafe_allow_html=True)

with col3:
    st.markdown(f"""
    <div class="metric-card">
        <div class="value value-red">❌ {dropped_count}</div>
        <div class="label">Dropped</div>
    </div>
    """, unsafe_allow_html=True)

with col4:
    st.markdown(f"""
    <div class="metric-card">
        <div class="value value-yellow">⏳ {pending_count}</div>
        <div class="label">Pending</div>
    </div>
    """, unsafe_allow_html=True)

with col5:
    st.markdown(f"""
    <div class="metric-card">
        <div class="value value-blue">{conv_rate}%</div>
        <div class="label">🎯 Conversion Rate</div>
        <div class="delta">↑ {conv_rate}%</div>
    </div>
    """, unsafe_allow_html=True)

st.divider()

# ============================================
# SECTION 2: EXECUTIVE SUMMARY BOXES
# ============================================
col1, col2, col3 = st.columns(3)

with col1:
    st.markdown("""
    <div class="exec-box exec-success">
        <h4>✅ Key Wins</h4>
        <ul>
            <li><b>81.1%</b> Overall Conversion</li>
            <li><b>100%</b> Interview Completion</li>
            <li><b>4 Schools</b> with 90%+ Conversion</li>
        </ul>
    </div>
    """, unsafe_allow_html=True)

with col2:
    st.markdown("""
    <div class="exec-box exec-warning">
        <h4>⚠️ Critical Issues</h4>
        <ul>
            <li><b>52%</b> Don't Take Test</li>
            <li><b>17.3%</b> Coach Performance Gap</li>
            <li><b>10</b> Students Pending 60+ Days</li>
        </ul>
    </div>
    """, unsafe_allow_html=True)

with col3:
    st.markdown("""
    <div class="exec-box exec-info">
        <h4>🚀 Quick Wins</h4>
        <ul>
            <li>📝 Make Test Mandatory</li>
            <li>👨‍🏫 Coach Peer Learning</li>
            <li>📞 Follow-up At-Risk</li>
        </ul>
    </div>
    """, unsafe_allow_html=True)

st.divider()

# ============================================
# SECTION 3: FUNNEL ANALYSIS
# ============================================
st.markdown('<h2 class="section-header"><span class="icon">🔽</span> Funnel Analysis — Where Students Drop</h2>', unsafe_allow_html=True)

col1, col2 = st.columns([2, 1])

with col1:
    stages = ['Registration', 'Test Taken', 'Interview', 'Admission Letter', 'Confirmation']
    stage_counts = [reg_count, test_count, interview_count, letter_count, confirmed_count]
    
    funnel_df = pd.DataFrame({'Stage': stages, 'Count': stage_counts})
    
    fig = px.funnel(funnel_df, x='Count', y='Stage', 
                    title='Student Journey: Registration to Confirmation')
    fig.update_traces(
        marker=dict(color='#2b6cb0', line=dict(width=2, color='#0a0e17')), 
        textinfo='value+percent total',
        textfont=dict(color='#ffffff', size=13)
    )
    fig.update_layout(
        height=400,
        paper_bgcolor='rgba(10,14,23,0)',
        plot_bgcolor='rgba(10,14,23,0)',
        font=dict(color='#cbd5e0', size=12),
        title_font=dict(color='#ffffff', size=16)
    )
    st.plotly_chart(fig, use_container_width=True)

with col2:
    st.markdown('<p class="subsection-header">Stage Drop-off</p>', unsafe_allow_html=True)
    
    drop_data = []
    for i in range(1, len(funnel_df)):
        if funnel_df.iloc[i-1]['Count'] > 0:
            drop_pct = ((funnel_df.iloc[i-1]['Count'] - funnel_df.iloc[i]['Count']) / funnel_df.iloc[i-1]['Count'] * 100)
            drop_data.append({
                'From': funnel_df.iloc[i-1]['Stage'],
                'To': funnel_df.iloc[i]['Stage'],
                'Drop_%': round(drop_pct, 1),
                'Count': f"{funnel_df.iloc[i-1]['Count']} → {funnel_df.iloc[i]['Count']}"
            })
    
    for item in drop_data:
        if item['Drop_%'] > 30:
            card_class = 'drop-card drop-card-high'
            emoji = "🔴"
        elif item['Drop_%'] > 15:
            card_class = 'drop-card drop-card-medium'
            emoji = "🟡"
        else:
            card_class = 'drop-card drop-card-low'
            emoji = "🟢"
        
        st.markdown(f"""
        <div class="{card_class}">
            <b>{item['From']} → {item['To']}</b><br>
            {emoji} <b>{item['Drop_%']}%</b> drop ({item['Count']})
        </div>
        """, unsafe_allow_html=True)

st.divider()

# ============================================
# SECTION 4: SCHOOL & COACH PERFORMANCE
# ============================================
st.markdown('<h2 class="section-header"><span class="icon">🏫</span> School & Coach Performance</h2>', unsafe_allow_html=True)

col1, col2 = st.columns(2)

with col1:
    st.markdown('<p class="subsection-header">School Performance</p>', unsafe_allow_html=True)
    if "School" in f.columns:
        school_perf = conversion_by(f, "School")
        if len(school_perf) > 0:
            fig = px.bar(school_perf, x='School', y='Conversion_Rate',
                         color='Conversion_Rate', color_continuous_scale='RdYlGn',
                         text='Conversion_Rate', title='Conversion Rate by School')
            fig.update_traces(textposition='outside', texttemplate='%{text}%',
                            marker=dict(line=dict(width=1, color='#0a0e17')))
            fig.update_layout(height=380,
                             paper_bgcolor='rgba(10,14,23,0)',
                             plot_bgcolor='rgba(10,14,23,0)',
                             font=dict(color='#cbd5e0'),
                             title_font=dict(color='#ffffff'))
            st.plotly_chart(fig, use_container_width=True)
            
            best = school_perf.iloc[0]
            worst = school_perf.iloc[-1]
            st.markdown(f"""
            <div style="background: #141c2b; padding: 10px 14px; border-radius: 8px; margin-top: 8px; border: 1px solid #1a2332; font-size: 13px; color: #cbd5e0;">
                🏆 <b style="color: #ffffff;">Best:</b> {best['School']} ({best['Conversion_Rate']}%) &nbsp;·&nbsp; 
                📉 <b style="color: #ffffff;">Worst:</b> {worst['School']} ({worst['Conversion_Rate']}%)
            </div>
            """, unsafe_allow_html=True)

with col2:
    st.markdown('<p class="subsection-header">Coach Performance</p>', unsafe_allow_html=True)
    if "Admission Coach" in f.columns:
        coach_perf = conversion_by(f, "Admission Coach", min_samples=3)
        if len(coach_perf) > 0:
            fig = px.bar(coach_perf, x='Admission Coach', y='Conversion_Rate',
                         color='Conversion_Rate', color_continuous_scale='RdYlGn',
                         text='Conversion_Rate', title='Coach Performance (Min 3 Apps)')
            fig.update_traces(textposition='outside', texttemplate='%{text}%',
                            marker=dict(line=dict(width=1, color='#0a0e17')))
            fig.update_layout(height=380,
                             paper_bgcolor='rgba(10,14,23,0)',
                             plot_bgcolor='rgba(10,14,23,0)',
                             font=dict(color='#cbd5e0'),
                             title_font=dict(color='#ffffff'))
            st.plotly_chart(fig, use_container_width=True)
            
            if len(coach_perf) > 1:
                gap = coach_perf.iloc[0]['Conversion_Rate'] - coach_perf.iloc[-1]['Conversion_Rate']
                st.markdown(f"""
                <div style="background: #1a1a0e; padding: 10px 14px; border-radius: 8px; margin-top: 8px; border: 1px solid #f6ad55; font-size: 13px; color: #f6ad55;">
                    ⚠️ <b>Performance Gap:</b> {gap:.1f}% between top and bottom coaches
                </div>
                """, unsafe_allow_html=True)

st.divider()

# ============================================
# SECTION 5: MONTHLY TRENDS
# ============================================
st.markdown('<h2 class="section-header"><span class="icon">📅</span> Monthly Trends</h2>', unsafe_allow_html=True)

if "Month" in f.columns and "Status_Clean" in f.columns:
    monthly = f.groupby("Month")["Status_Clean"].value_counts().unstack(fill_value=0).reset_index()
    monthly_long = monthly.melt(id_vars="Month", var_name="Status", value_name="Count")
    
    month_order = ['Feb\'24', 'Mar\'25', 'Apr\'25', 'June\'25', 'July\'25', 
                   'Aug\'25', 'Sep\'25', 'Oct\'25', 'Nov\'25', 'Dec\'25']
    monthly_long['Month'] = pd.Categorical(monthly_long['Month'], categories=month_order, ordered=True)
    monthly_long = monthly_long.sort_values('Month')
    
    monthly_conv = f.groupby('Month').agg(
        Total=('Is_Confirmed', 'count'),
        Confirmed=('Is_Confirmed', 'sum')
    ).reset_index()
    monthly_conv['Conversion_Rate'] = (monthly_conv['Confirmed'] / monthly_conv['Total'] * 100).round(1)
    monthly_conv['Month'] = pd.Categorical(monthly_conv['Month'], categories=month_order, ordered=True)
    monthly_conv = monthly_conv.sort_values('Month')
    
    fig = make_subplots(specs=[[{"secondary_y": True}]])
    
    fig.add_trace(
        go.Bar(x=monthly_long['Month'], y=monthly_long['Count'], 
               name='Applications', marker_color='#2b6cb0'),
        secondary_y=False
    )
    
    fig.add_trace(
        go.Scatter(x=monthly_conv['Month'], y=monthly_conv['Conversion_Rate'], 
                   name='Conversion Rate %', mode='lines+markers', 
                   line=dict(color='#fc8181', width=2.5),
                   marker=dict(size=8, color='#fc8181')),
        secondary_y=True
    )
    
    fig.update_layout(title='Monthly Applications & Conversion Rate', height=380,
                     xaxis_title='Month',
                     paper_bgcolor='rgba(10,14,23,0)',
                     plot_bgcolor='rgba(10,14,23,0)',
                     font=dict(color='#cbd5e0'),
                     title_font=dict(color='#ffffff'))
    fig.update_yaxes(title_text="Applications", secondary_y=False, color='#cbd5e0')
    fig.update_yaxes(title_text="Conversion Rate %", secondary_y=True, color='#cbd5e0')
    
    st.plotly_chart(fig, use_container_width=True)

st.divider()

# ============================================
# SECTION 6: LEAD SOURCE & GEOGRAPHIC
# ============================================
st.markdown('<h2 class="section-header"><span class="icon">📌</span> Lead Source & Geographic Analysis</h2>', unsafe_allow_html=True)

col1, col2 = st.columns(2)

with col1:
    st.markdown('<p class="subsection-header">Lead Source Performance</p>', unsafe_allow_html=True)
    if "Lead source" in f.columns:
        lead_perf = conversion_by(f, "Lead source", min_samples=2)
        lead_perf = lead_perf.sort_values('Total', ascending=False).head(10)
        
        if len(lead_perf) > 0:
            fig = px.bar(lead_perf, x='Lead source', y='Total', 
                         color='Conversion_Rate', color_continuous_scale='RdYlGn',
                         text='Conversion_Rate', title='Top 10 Lead Sources')
            fig.update_traces(textposition='outside', texttemplate='%{text}%',
                            marker=dict(line=dict(width=1, color='#0a0e17')))
            fig.update_layout(height=350,
                             paper_bgcolor='rgba(10,14,23,0)',
                             plot_bgcolor='rgba(10,14,23,0)',
                             font=dict(color='#cbd5e0'),
                             title_font=dict(color='#ffffff'))
            st.plotly_chart(fig, use_container_width=True)

with col2:
    st.markdown('<p class="subsection-header">Geographic Distribution</p>', unsafe_allow_html=True)
    if "States" in f.columns:
        state_data = f['States'].value_counts().reset_index()
        state_data.columns = ['State', 'Count']
        state_data = state_data.head(10)
        
        fig = px.bar(state_data, x='State', y='Count', color='Count',
                     color_continuous_scale='Blues', title='Top 10 States')
        fig.update_layout(height=350,
                         paper_bgcolor='rgba(10,14,23,0)',
                         plot_bgcolor='rgba(10,14,23,0)',
                         font=dict(color='#cbd5e0'),
                         title_font=dict(color='#ffffff'))
        st.plotly_chart(fig, use_container_width=True)

st.divider()

# ============================================
# SECTION 7: DROP REASONS & QUALIFICATION
# ============================================
st.markdown('<h2 class="section-header"><span class="icon">❌</span> Drop Analysis & Student Profile</h2>', unsafe_allow_html=True)

col1, col2 = st.columns(2)

with col1:
    st.markdown('<p class="subsection-header">Why Applicants Drop</p>', unsafe_allow_html=True)
    dropped_df = f[f["Status"] == "Dropped"].copy() if "Status" in f.columns else pd.DataFrame()
    
    if len(dropped_df) > 0:
        dropped_df['Drop Category'] = dropped_df.apply(categorize_reason, axis=1)
        drop_counts = dropped_df['Drop Category'].value_counts().reset_index()
        drop_counts.columns = ['Reason', 'Count']
        drop_counts['Percentage'] = (drop_counts['Count'] / len(dropped_df) * 100).round(1)
        
        fig = px.pie(drop_counts, values='Count', names='Reason',
                     title=f'Drop Reasons (n={len(dropped_df)})',
                     color_discrete_sequence=['#63b3ed', '#48bb78', '#f6ad55', '#fc8181', '#b794f4', '#ed64a6'])
        fig.update_traces(textposition='inside', textinfo='percent+label',
                         textfont=dict(color='#ffffff', size=12))
        fig.update_layout(height=350,
                         paper_bgcolor='rgba(10,14,23,0)',
                         plot_bgcolor='rgba(10,14,23,0)',
                         font=dict(color='#cbd5e0'),
                         title_font=dict(color='#ffffff'))
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("No dropped applications")

with col2:
    st.markdown('<p class="subsection-header">Qualification Analysis</p>', unsafe_allow_html=True)
    if "Qualification" in f.columns:
        qualification_groups = {
            '10th Pass': ['10th Pass', '10th', 'Matric'],
            '12th Pass': ['12th Pass', '12th', 'Intermediate'],
            'Graduate': ['Graduate', 'Graduation', 'Bachelors', 'Bachelor'],
            'Post Graduate': ['Post Graduate', 'Masters', 'MA', 'M.Sc', 'MBA'],
            'Pursuing': ['Pursuing', 'Pursuing Graduation']
        }
        
        f['Qualification_Group'] = 'Other'
        for group, keywords in qualification_groups.items():
            for keyword in keywords:
                f.loc[f['Qualification'].str.contains(keyword, case=False, na=False), 'Qualification_Group'] = group
        
        qual_impact = f.groupby('Qualification_Group').agg(
            Total=('Is_Confirmed', 'count'),
            Confirmed=('Is_Confirmed', 'sum')
        ).reset_index()
        qual_impact['Conversion_Rate'] = (qual_impact['Confirmed'] / qual_impact['Total'] * 100).round(1)
        qual_impact = qual_impact.sort_values('Total', ascending=False)
        
        fig = px.bar(qual_impact, x='Qualification_Group', y='Total',
                     color='Conversion_Rate', color_continuous_scale='Blues',
                     text='Total', title='Students by Qualification')
        fig.update_traces(textposition='outside')
        fig.update_layout(height=300,
                         paper_bgcolor='rgba(10,14,23,0)',
                         plot_bgcolor='rgba(10,14,23,0)',
                         font=dict(color='#cbd5e0'),
                         title_font=dict(color='#ffffff'))
        st.plotly_chart(fig, use_container_width=True)

st.divider()

# ============================================
# SECTION 8: DAYS ANALYSIS & AT-RISK
# ============================================
st.markdown('<h2 class="section-header"><span class="icon">⏱️</span> Time Analysis & At-Risk</h2>', unsafe_allow_html=True)

col1, col2 = st.columns(2)

with col1:
    st.markdown('<p class="subsection-header">Days to Confirmation</p>', unsafe_allow_html=True)
    days = f.loc[f["Status"] == "Confirmed", "Days"].dropna() if "Days" in f.columns else pd.Series()
    
    if len(days) > 0:
        fig = px.histogram(days, nbins=20, color_discrete_sequence=["#2b6cb0"],
                          title=f"Distribution (n={len(days)})")
        fig.add_vline(x=days.median(), line_dash="dash", line_color="#fc8181", 
                     annotation_text=f"Median: {days.median():.0f}d",
                     annotation_font=dict(color='#cbd5e0'))
        fig.add_vline(x=days.mean(), line_dash="dash", line_color="#48bb78",
                     annotation_text=f"Mean: {days.mean():.0f}d",
                     annotation_font=dict(color='#cbd5e0'))
        fig.update_layout(height=350,
                         paper_bgcolor='rgba(10,14,23,0)',
                         plot_bgcolor='rgba(10,14,23,0)',
                         font=dict(color='#cbd5e0'),
                         title_font=dict(color='#ffffff'))
        st.plotly_chart(fig, use_container_width=True)

with col2:
    st.markdown('<p class="subsection-header">At-Risk Applicants (60+ Days)</p>', unsafe_allow_html=True)
    
    if "Bucket" in f.columns:
        at_risk = f[f["Bucket"] == "After 60 Days"]
        
        if len(at_risk) > 0:
            show_cols = ['Student Name', 'Admission Coach', 'School', 'Days']
            available_cols = [col for col in show_cols if col in at_risk.columns]
            
            if available_cols:
                at_risk_display = at_risk[available_cols].sort_values('Days', ascending=False)
                st.dataframe(at_risk_display, use_container_width=True, height=300)
                st.markdown(f"""
                <div class="drop-card drop-card-high" style="margin-top: 10px; background: #1a0a0a; border-color: #fc8181;">
                    🔴 <b>{len(at_risk)}</b> applicants pending for 60+ days
                </div>
                """, unsafe_allow_html=True)
            else:
                st.info("At-risk data available but columns not found")
        else:
            st.info("✅ No at-risk applicants in current filter")

st.divider()

# ============================================
# SECTION 9: KEY INSIGHTS & RECOMMENDATIONS
# ============================================
st.markdown('<h2 class="section-header"><span class="icon">💡</span> Key Insights & Recommendations</h2>', unsafe_allow_html=True)

insights = []
recommendations = []

# Overall
insights.append(f"Overall Conversion: {conv_rate}% ({confirmed_count} confirmed of {confirmed_count+dropped_count} decided)")

# Test impact
if 'Test_Clean' in f.columns:
    test_yes_data = f[f['Test_Clean'] == 'Yes']
    test_no_data = f[f['Test_Clean'] == 'No']
    if len(test_yes_data) > 0 and len(test_no_data) > 0:
        test_conv = test_yes_data['Is_Confirmed'].mean() * 100
        no_test_conv = test_no_data['Is_Confirmed'].mean() * 100
        diff = test_conv - no_test_conv
        insights.append(f"Test Impact: Students who took Test have {diff:.1f}% higher conversion")
        if diff > 10:
            recommendations.append(f"📝 Make Test mandatory - {len(test_no_data)} students haven't taken it")

# Coach gap
if "Admission Coach" in f.columns and 'coach_perf' in locals() and len(coach_perf) > 1:
    gap = coach_perf.iloc[0]['Conversion_Rate'] - coach_perf.iloc[-1]['Conversion_Rate']
    if gap > 10:
        insights.append(f"⚠️ Coach Gap: {gap:.1f}% between top and bottom coaches")
        recommendations.append(f"👨‍🏫 Implement peer coaching between top and bottom performers")

# At-risk
at_risk_count = len(f[f["Bucket"] == "After 60 Days"]) if "Bucket" in f.columns else 0
if at_risk_count > 0:
    insights.append(f"⚠️ At-Risk: {at_risk_count} applicants pending 60+ days")
    recommendations.append(f"📞 Follow up on {at_risk_count} at-risk applicants immediately")

# School performance
if "School" in f.columns and 'school_perf' in locals() and len(school_perf) > 0:
    worst = school_perf.iloc[-1]
    if worst['Conversion_Rate'] < 60:
        insights.append(f"⚠️ Worst School: {worst['School']} at {worst['Conversion_Rate']}%")
        recommendations.append(f"📚 Review admission process at {worst['School']}")

# Display
col_insights, col_recs = st.columns([2, 1])

with col_insights:
    st.markdown('<p class="subsection-header">Key Findings</p>', unsafe_allow_html=True)
    for insight in insights:
        if "⚠️" in insight:
            st.markdown(f"""
            <div class="insight-card insight-warning">
                {insight}
            </div>
            """, unsafe_allow_html=True)
        else:
            st.markdown(f"""
            <div class="insight-card">
                {insight}
            </div>
            """, unsafe_allow_html=True)

with col_recs:
    st.markdown('<p class="subsection-header">Actionable Recommendations</p>', unsafe_allow_html=True)
    if recommendations:
        for i, rec in enumerate(recommendations[:5], 1):
            st.markdown(f"""
            <div class="rec-card">
                {i}. {rec}
            </div>
            """, unsafe_allow_html=True)
    else:
        st.markdown("""
        <div class="insight-card insight-success">
            ✅ All metrics look good! Continue monitoring.
        </div>
        """, unsafe_allow_html=True)

st.divider()

# ============================================
# DATA EXPORT
# ============================================
with st.expander("📋 View Raw Data", expanded=False):
    st.dataframe(f, use_container_width=True)
    
    csv = f.to_csv(index=False).encode('utf-8')
    st.download_button(
        label="📥 Download Filtered Data CSV",
        data=csv,
        file_name="filtered_admissions_data.csv",
        mime="text/csv"
    )

st.divider()
st.caption(f"Built with Streamlit · Updated: {datetime.now().strftime('%Y-%m-%d %H:%M')}")