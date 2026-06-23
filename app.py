import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import base64
from pathlib import Path

def get_logo_b64():
    # Try multiple file names and formats
    for fname in ["europe_bank_logo.png", "europe_bank_logo.jpeg", 
                  "europe_bank_logo.jpg", "europe_bank_logo (1).jpeg",
                  "europe_bank_logo (1).png"]:
        p = Path(fname)
        if p.exists():
            ext = p.suffix.lower()
            mime = "image/jpeg" if ext in [".jpg",".jpeg"] else "image/png"
            with open(p,"rb") as f:
                data = base64.b64encode(f.read()).decode()
            return data, mime
    return None, None

st.set_page_config(
    page_title="European Bank Churn Analytics",
    page_icon="🏦",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
html, body, [class*="css"] { font-family: 'Inter', sans-serif; }

/* Background */
.main { background-color: #f0f4f8; }
[data-testid="stSidebar"] { background: #1a237e; }
[data-testid="stSidebar"] * { color: #ffffff !important; }
[data-testid="stSidebar"] .stSelectbox label,
[data-testid="stSidebar"] .stMultiSelect label,
[data-testid="stSidebar"] h1, h2, h3 { color: #ffffff !important; }
[data-testid="stSidebar"] [data-baseweb="select"] { background: #283593; border-radius: 8px; }

#MainMenu {visibility:hidden;} footer {visibility:hidden;} header {visibility:hidden;}

/* Hero */
.hero-box {
    background: linear-gradient(135deg, #1a237e 0%, #1565c0 60%, #0288d1 100%);
    border-radius: 20px;
    padding: 30px 40px;
    margin-bottom: 24px;
    display: flex;
    align-items: center;
    gap: 24px;
}
.hero-title { font-size: 1.9rem; font-weight: 700; color: #ffffff; margin: 0; }
.hero-sub { font-size: 0.9rem; color: #b3d4f5; margin: 4px 0 0 0; }

/* KPI Cards */
.kpi-card {
    border-radius: 14px;
    padding: 20px 16px;
    text-align: center;
    min-height: 110px;
    display: flex; flex-direction: column;
    justify-content: center; align-items: center;
    box-shadow: 0 4px 15px rgba(0,0,0,0.1);
}
.kpi-total    { background: linear-gradient(135deg, #5c6bc0, #3949ab); }
.kpi-active   { background: linear-gradient(135deg, #26a69a, #00796b); }
.kpi-inactive { background: linear-gradient(135deg, #ef5350, #c62828); }
.kpi-churned  { background: linear-gradient(135deg, #ff7043, #e64a19); }
.kpi-retained { background: linear-gradient(135deg, #42a5f5, #1565c0); }
.kpi-rate     { background: linear-gradient(135deg, #ab47bc, #7b1fa2); }

.kpi-value { font-size: 1.9rem; font-weight: 800; color: #fff; line-height: 1; }
.kpi-label { font-size: 0.7rem; color: rgba(255,255,255,0.85); margin-top: 6px;
             text-transform: uppercase; letter-spacing: 0.1em; }
.kpi-delta { font-size: 0.75rem; color: rgba(255,255,255,0.9); margin-top: 4px; font-weight: 600; }

/* Section headers */
.sec-header {
    font-size: 1.15rem; font-weight: 700; color: #1a237e;
    border-left: 4px solid #1565c0; padding-left: 12px;
    margin: 28px 0 16px 0;
}
.sec-header-icon { margin-right: 6px; }

/* Insight box */
.insight-box {
    background: #ffffff;
    border-left: 4px solid #1565c0;
    border-radius: 10px;
    padding: 16px 20px;
    margin: 8px 0;
    box-shadow: 0 2px 8px rgba(0,0,0,0.06);
}
.insight-text { font-size: 0.92rem; color: #37474f; margin: 0; }

/* Country card */
.country-card {
    background: linear-gradient(135deg, #1565c0, #0288d1);
    border-radius: 12px; padding: 18px 20px;
    margin-bottom: 10px; color: white;
    box-shadow: 0 4px 12px rgba(21,101,192,0.3);
}
.country-card-title { font-size: 0.78rem; opacity: 0.85; text-transform: uppercase; letter-spacing: 0.08em; }
.country-card-value { font-size: 1.7rem; font-weight: 800; margin-top: 2px; }

/* White card */
.white-card {
    background: #ffffff;
    border-radius: 14px;
    padding: 20px;
    box-shadow: 0 2px 12px rgba(0,0,0,0.07);
    margin-bottom: 16px;
}
</style>
""", unsafe_allow_html=True)

# ── Load Data ──────────────────────────────────────────────────────────────────
@st.cache_data
def load_data():
    for fname in ["European_Bank (2).csv","European_Bank.csv","european_bank.csv","Bank_Churn.csv","churn.csv"]:
        try:
            return pd.read_csv(fname)
        except FileNotFoundError:
            continue
    np.random.seed(42)
    n = 10000
    geo = np.random.choice(['France','Spain','Germany'], n, p=[0.5,0.25,0.25])
    age = np.random.randint(18,75,n)
    tenure = np.random.randint(0,11,n)
    balance = np.where(np.random.rand(n)<0.3, 0, np.random.uniform(1000,250000,n))
    credit = np.random.randint(350,851,n)
    salary = np.random.uniform(11,200000,n)
    products = np.random.choice([1,2,3,4],n,p=[0.5,0.46,0.02,0.02])
    gender = np.random.choice(['Male','Female'],n,p=[0.55,0.45])
    active = np.random.choice([0,1],n,p=[0.49,0.51])
    crcard = np.random.choice([0,1],n,p=[0.29,0.71])
    churn_prob = (0.05 + 0.15*(geo=='Germany') + 0.10*(gender=='Female') +
                  0.12*(age>45).astype(int) + 0.08*(products>2).astype(int) - 0.08*active)
    exited = (np.random.rand(n) < churn_prob).astype(int)
    return pd.DataFrame({'Year':2025,'CustomerId':range(15600000,15600000+n),
        'Surname':['Customer']*n,'CreditScore':credit,'Geography':geo,'Gender':gender,
        'Age':age,'Tenure':tenure,'Balance':balance,'NumOfProducts':products,
        'HasCrCard':crcard,'IsActiveMember':active,'EstimatedSalary':salary,'Exited':exited})

df_raw = load_data()

@st.cache_data
def prepare(df):
    df = df.copy()
    for c in ['Surname','Year']:
        if c in df.columns: df.drop(columns=[c], inplace=True)
    df['AgeGroup'] = pd.cut(df['Age'], bins=[0,30,45,60,120], labels=['18–30','31–45','46–60','61+'])
    df['CreditBand'] = pd.cut(df['CreditScore'], bins=[0,579,669,850], labels=['Low','Medium','High'])
    df['TenureGroup'] = pd.cut(df['Tenure'], bins=[-1,2,6,10], labels=['New (0–2y)','Mid-Term (3–6y)','Long-Term (7+y)'])
    df['BalanceSeg'] = pd.cut(df['Balance'], bins=[-1,0,50000,250001], labels=['Zero Balance','Low Balance','High Balance'])
    df['ProductType'] = df['NumOfProducts'].apply(lambda x: 'Multi Product' if x>1 else 'Single Product')
    df['ChurnLabel'] = df['Exited'].map({0:'Retained',1:'Churned'})
    df['ActiveLabel'] = df['IsActiveMember'].map({0:'Inactive',1:'Active'})
    return df

df = prepare(df_raw)

# colours
C1='#1565c0'; C2='#ef5350'; C3='#26a69a'; C4='#ffa726'; C5='#ab47bc'
BG='rgba(0,0,0,0)'; FC='#37474f'; GC='#e8eaf6'

def clayout(fig, h=340):
    fig.update_layout(paper_bgcolor=BG, plot_bgcolor=BG,
        font=dict(color=FC,size=11), height=h,
        margin=dict(l=8,r=8,t=36,b=8),
        legend=dict(bgcolor='rgba(0,0,0,0)', font=dict(size=10)))
    fig.update_xaxes(gridcolor=GC, zeroline=False)
    fig.update_yaxes(gridcolor=GC, zeroline=False)
    return fig

# ── SIDEBAR ────────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## 🏦 Filters")
    st.markdown("---")
    geo_all = sorted(df['Geography'].unique())
    geo_sel = st.multiselect("🌍 Geography", geo_all, default=geo_all)
    gender_all = sorted(df['Gender'].unique())
    gender_sel = st.multiselect("👤 Gender", gender_all, default=gender_all)
    age_range = st.slider("📅 Age Range", int(df['Age'].min()), int(df['Age'].max()),
                          (int(df['Age'].min()), int(df['Age'].max())))
    tenure_range = st.slider("📆 Tenure (Years)", 0, 10, (0, 10))
    prod_all = ['Single Product','Multi Product']
    prod_sel = st.multiselect("📦 Product Type", prod_all, default=prod_all)
    st.markdown("---")
    active_opt = st.radio("⚡ Member Status", ["All","Active Only","Inactive Only"])

mask = (df['Geography'].isin(geo_sel) & df['Gender'].isin(gender_sel) &
        df['Age'].between(age_range[0], age_range[1]) &
        df['Tenure'].between(tenure_range[0], tenure_range[1]) &
        df['ProductType'].isin(prod_sel))
if active_opt == "Active Only": mask &= df['IsActiveMember']==1
elif active_opt == "Inactive Only": mask &= df['IsActiveMember']==0
dff = df[mask]
if len(dff)==0:
    st.warning("No data for selected filters."); st.stop()

# ── HERO ───────────────────────────────────────────────────────────────────────
logo_b64, logo_mime = get_logo_b64()
col_logo, col_title = st.columns([1, 5])
with col_logo:
    if logo_b64:
        st.markdown(f"""
        <div style="display:flex;align-items:center;justify-content:center;margin-top:4px;">
            <img src="data:{logo_mime};base64,{logo_b64}"
                 style="width:110px;height:110px;object-fit:contain;
                        border-radius:12px;background:white;
                        box-shadow:0 4px 16px rgba(26,35,126,0.18);padding:6px;" />
        </div>""", unsafe_allow_html=True)
    else:
        st.markdown("""
        <div style="background:linear-gradient(135deg,#1a237e,#1565c0);
             border-radius:50%;width:90px;height:90px;display:flex;
             align-items:center;justify-content:center;font-size:2.8rem;margin-top:8px;">
            🏦
        </div>""", unsafe_allow_html=True)
with col_title:
    st.markdown(f"""
    <div style="padding:8px 0;">
        <div style="font-size:1.8rem;font-weight:800;color:#1a237e;line-height:1.1;">
            Customer Engagement & Churn Pattern Analytics
        </div>
        <div style="font-size:0.9rem;color:#546e7a;margin-top:4px;">
            European Banking · France · Spain · Germany · <b>{len(dff):,}</b> customers in view
        </div>
    </div>""", unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# ── TOP KPI ROW ────────────────────────────────────────────────────────────────
total    = len(dff)
churned  = int(dff['Exited'].sum())
retained = total - churned
active_n = int(dff['IsActiveMember'].sum())
inactive_n = total - active_n
churn_rate = churned/total*100
retain_rate = retained/total*100

k1,k2,k3,k4,k5,k6 = st.columns(6)
def kpi(col, cls, val, label, delta=""):
    col.markdown(f"""
    <div class="kpi-card {cls}">
        <div class="kpi-value">{val}</div>
        <div class="kpi-label">{label}</div>
        {"<div class='kpi-delta'>"+delta+"</div>" if delta else ""}
    </div>""", unsafe_allow_html=True)

kpi(k1,'kpi-total',   f"{total:,}",    "Total Customers", f"↑ {total:,}")
kpi(k2,'kpi-active',  f"{active_n:,}", "Active Customers", f"↑ {active_n:,}")
kpi(k3,'kpi-inactive',f"{inactive_n:,}","Inactive Customers", f"↓ {inactive_n:,}")
kpi(k4,'kpi-churned', f"{churned:,}",  "Churned Customers", f"↓ {churned:,}")
kpi(k5,'kpi-retained',f"{retained:,}", "Retained Customers", f"✔ {retained:,}")
kpi(k6,'kpi-rate',    f"{churn_rate:.1f}%","Churn Rate", f"Retention: {retain_rate:.1f}%")

st.markdown("<br>", unsafe_allow_html=True)

# ── TABS ───────────────────────────────────────────────────────────────────────
tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
    "📊 Dashboard", "🔁 Retention", "📦 Product Usage",
    "⚠️ Churn Analysis", "💰 Financial", "🌍 Geography"
])

# ═══════════════════════════════════════════════════════
# TAB 1 — DASHBOARD OVERVIEW
# ═══════════════════════════════════════════════════════
with tab1:
    st.markdown('<div class="sec-header">📊 Overall Churn Distribution</div>', unsafe_allow_html=True)
    c1, c2 = st.columns(2)
    with c1:
        counts = dff['ChurnLabel'].value_counts()
        fig = go.Figure(go.Pie(labels=counts.index, values=counts.values, hole=0.6,
            marker_colors=[C2,C1], textinfo='percent+label', textfont_size=12))
        fig.add_annotation(text=f"<b>{churn_rate:.1f}%</b><br>Churn",
            x=0.5,y=0.5,showarrow=False,font=dict(size=16,color=C2))
        clayout(fig, 320); st.plotly_chart(fig, use_container_width=True)
    with c2:
        prod = dff.groupby('NumOfProducts')['Exited'].agg(['sum','count']).reset_index()
        prod['rate'] = prod['sum']/prod['count']*100
        fig = px.bar(prod, x='NumOfProducts', y='rate',
            color='rate', color_continuous_scale=[C1,C2],
            labels={'NumOfProducts':'Products Held','rate':'Churn Rate %'},
            text=prod['rate'].round(1).astype(str)+'%',
            title='Churn Rate by Number of Products')
        fig.update_traces(textposition='outside')
        fig.update_coloraxes(showscale=False)
        clayout(fig, 320); st.plotly_chart(fig, use_container_width=True)

    c3, c4 = st.columns(2)
    with c3:
        act = dff.groupby(['ActiveLabel','ChurnLabel']).size().reset_index(name='Count')
        fig = px.bar(act, x='ActiveLabel', y='Count', color='ChurnLabel', barmode='group',
            color_discrete_map={'Churned':C2,'Retained':C1},
            title='Active vs Inactive — Churn Comparison')
        clayout(fig, 300); st.plotly_chart(fig, use_container_width=True)
    with c4:
        gen = dff.groupby('Gender')['Exited'].agg(['sum','count']).reset_index()
        gen['rate'] = gen['sum']/gen['count']*100
        fig = px.bar(gen, x='Gender', y='rate',
            color='Gender', color_discrete_map={'Male':C1,'Female':C2},
            text=gen['rate'].round(1).astype(str)+'%',
            title='Churn Rate by Gender')
        fig.update_traces(textposition='outside')
        clayout(fig, 300); st.plotly_chart(fig, use_container_width=True)

# ═══════════════════════════════════════════════════════
# TAB 2 — RETENTION
# ═══════════════════════════════════════════════════════
with tab2:
    st.markdown('<div class="sec-header">🔁 Retention Analysis</div>', unsafe_allow_html=True)
    r1, r2, r3 = st.columns(3)
    r1.markdown(f"""<div class="kpi-card kpi-retained" style="min-height:90px;">
        <div class="kpi-value">✔ {retained:,}</div><div class="kpi-label">Retained Customers</div></div>""",
        unsafe_allow_html=True)
    r2.markdown(f"""<div class="kpi-card kpi-active" style="min-height:90px;">
        <div class="kpi-value">{retain_rate:.2f}%</div><div class="kpi-label">Average Retention Rate</div></div>""",
        unsafe_allow_html=True)
    r3.markdown(f"""<div class="kpi-card kpi-total" style="min-height:90px;">
        <div class="kpi-value">{active_n:,}</div><div class="kpi-label">Active Members</div></div>""",
        unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    c1, c2 = st.columns(2)
    with c1:
        # Retention rate by product type
        ret_prod = dff.groupby('ProductType')['Exited'].agg(['sum','count']).reset_index()
        ret_prod['retention'] = (1 - ret_prod['sum']/ret_prod['count'])*100
        fig = px.bar(ret_prod, x='ProductType', y='retention',
            color='ProductType', color_discrete_sequence=[C3, C1],
            text=ret_prod['retention'].round(1).astype(str)+'%',
            title='Retention Rate by Product Type',
            labels={'retention':'Retention Rate (%)','ProductType':'Product Type'})
        fig.update_traces(textposition='outside')
        clayout(fig, 320); st.plotly_chart(fig, use_container_width=True)
    with c2:
        # Retention by tenure
        ten_ret = dff.groupby('TenureGroup', observed=True)['Exited'].agg(['sum','count']).reset_index()
        ten_ret['retention'] = (1 - ten_ret['sum']/ten_ret['count'])*100
        colors_pie = ['#ffa726','#ab47bc','#26a69a']
        fig = go.Figure(go.Pie(
            labels=ten_ret['TenureGroup'],
            values=ten_ret['retention'].round(1),
            hole=0.5, marker_colors=colors_pie,
            textinfo='label+percent'))
        fig.update_layout(title='Retention Rate by Tenure', height=320,
            paper_bgcolor=BG, font=dict(color=FC),
            margin=dict(l=8,r=8,t=36,b=8))
        st.plotly_chart(fig, use_container_width=True)

    # Insights
    st.markdown('<div class="sec-header">💡 Overview Insights</div>', unsafe_allow_html=True)
    multi_churn = dff[dff['ProductType']=='Multi Product']['Exited'].mean()*100
    age_churn = dff.groupby('AgeGroup', observed=True)['Exited'].mean().mul(100)
    top_age = age_churn.idxmax()
    ten_churn = dff.groupby('TenureGroup', observed=True)['Exited'].sum()
    top_ten = ten_churn.idxmax()
    for txt in [
        f"🔴 Multi Product users have a higher churn rate ({multi_churn:.1f}%).",
        f"🔵 Age group {top_age} has the highest number of churned customers.",
        f"🟣 {top_ten} customers account for the highest number of churned customers."
    ]:
        st.markdown(f'<div class="insight-box"><p class="insight-text">{txt}</p></div>',
                    unsafe_allow_html=True)

# ═══════════════════════════════════════════════════════
# TAB 3 — PRODUCT USAGE
# ═══════════════════════════════════════════════════════
with tab3:
    st.markdown('<div class="sec-header">📦 Product Utilization Analysis</div>', unsafe_allow_html=True)
    p1, p2 = st.columns(2)
    single_n = int((dff['ProductType']=='Single Product').sum())
    multi_n  = int((dff['ProductType']=='Multi Product').sum())
    p1.markdown(f"""<div class="kpi-card kpi-total" style="min-height:90px;">
        <div class="kpi-value">{single_n:,}</div><div class="kpi-label">Single Product Customers</div></div>""",
        unsafe_allow_html=True)
    p2.markdown(f"""<div class="kpi-card kpi-active" style="min-height:90px;">
        <div class="kpi-value">{multi_n:,}</div><div class="kpi-label">Multi Product Customers</div></div>""",
        unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    c1, c2 = st.columns(2)
    with c1:
        prod_ten = dff.groupby(['TenureGroup','ProductType'], observed=True).size().reset_index(name='Count')
        fig = px.bar(prod_ten, x='TenureGroup', y='Count', color='ProductType',
            color_discrete_map={'Multi Product':C3,'Single Product':C1},
            title='No. of Products Used by Tenure Group',
            labels={'TenureGroup':'Tenure Group','Count':'Total Products Used'})
        clayout(fig, 320); st.plotly_chart(fig, use_container_width=True)
    with c2:
        prod_age = dff.groupby(['AgeGroup','ProductType'], observed=True).size().reset_index(name='Count')
        fig = px.bar(prod_age, x='AgeGroup', y='Count', color='ProductType',
            color_discrete_map={'Multi Product':C4,'Single Product':C1},
            title='No. of Products Used by Age Group',
            labels={'AgeGroup':'Age Group','Count':'Total Products Used'})
        clayout(fig, 320); st.plotly_chart(fig, use_container_width=True)

# ═══════════════════════════════════════════════════════
# TAB 4 — CHURN ANALYSIS
# ═══════════════════════════════════════════════════════
with tab4:
    st.markdown('<div class="sec-header">⚠️ Churn Analysis</div>', unsafe_allow_html=True)
    ch1, ch2 = st.columns(2)
    ch1.markdown(f"""<div class="kpi-card kpi-churned" style="min-height:90px;">
        <div class="kpi-value">⚠ {churned:,}</div><div class="kpi-label">Churned Customers</div></div>""",
        unsafe_allow_html=True)
    ch2.markdown(f"""<div class="kpi-card kpi-rate" style="min-height:90px;">
        <div class="kpi-value">{churn_rate:.2f}%</div><div class="kpi-label">Average Churn Rate</div></div>""",
        unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    c1, c2 = st.columns(2)
    with c1:
        prod_churn = dff.groupby('NumOfProducts')['Exited'].agg(['sum','count']).reset_index()
        prod_churn['rate'] = prod_churn['sum']/prod_churn['count']*100
        fig = px.bar(prod_churn, x='NumOfProducts', y='rate',
            color='rate', color_continuous_scale=['#42a5f5',C2],
            text=prod_churn['rate'].round(2).astype(str)+'%',
            title='Churn Rate by No. of Products',
            labels={'NumOfProducts':'Number of Products','rate':'Churn Rate (%)'})
        fig.update_traces(textposition='outside')
        fig.update_coloraxes(showscale=False)
        clayout(fig, 320); st.plotly_chart(fig, use_container_width=True)
    with c2:
        age_churn = dff.groupby('AgeGroup', observed=True)['Exited'].sum().reset_index()
        fig = px.bar(age_churn, x='AgeGroup', y='Exited',
            color='AgeGroup', color_discrete_sequence=['#1565c0','#42a5f5',C2,'#ff8a65'],
            title='Age-wise Customer Churn Count',
            labels={'AgeGroup':'Age Group','Exited':'Number of Churned Customers'})
        clayout(fig, 320); st.plotly_chart(fig, use_container_width=True)

    c3, c4 = st.columns(2)
    with c3:
        ten_churn = dff.groupby('TenureGroup', observed=True)['Exited'].sum().reset_index()
        fig = px.bar(ten_churn, x='TenureGroup', y='Exited',
            color='TenureGroup', color_discrete_sequence=[C3,C4,'#ff7043'],
            title='Churn Rate by Tenure Group',
            labels={'TenureGroup':'Tenure Group','Exited':'Total Churned Customers'})
        clayout(fig, 300); st.plotly_chart(fig, use_container_width=True)
    with c4:
        # Heatmap — unique feature
        pivot = dff.groupby(['AgeGroup','Geography'], observed=True)['Exited'].mean().mul(100).round(1).reset_index()
        pvt = pivot.pivot(index='AgeGroup', columns='Geography', values='Exited').fillna(0)
        fig = px.imshow(pvt, color_continuous_scale=['#e3f2fd',C1,C2],
            text_auto=True, title='Churn Heatmap — Age × Geography')
        clayout(fig, 300); st.plotly_chart(fig, use_container_width=True)

# ═══════════════════════════════════════════════════════
# TAB 5 — FINANCIAL
# ═══════════════════════════════════════════════════════
with tab5:
    st.markdown('<div class="sec-header">💰 Financial Commitment vs Engagement</div>', unsafe_allow_html=True)
    cc_n   = int(dff['HasCrCard'].sum())
    premium = int((dff['Balance']>100000).sum())
    sticky  = int(((dff['Tenure']>=7) & (dff['NumOfProducts']>=2) & (dff['IsActiveMember']==1)).sum())

    f1,f2,f3 = st.columns(3)
    f1.markdown(f"""<div class="kpi-card kpi-total" style="min-height:90px;">
        <div class="kpi-value">💳 {cc_n:,}</div><div class="kpi-label">Credit Card Users</div></div>""",
        unsafe_allow_html=True)
    f2.markdown(f"""<div class="kpi-card kpi-active" style="min-height:90px;">
        <div class="kpi-value">⭐ {premium:,}</div><div class="kpi-label">Premium Customers (Balance>€100k)</div></div>""",
        unsafe_allow_html=True)
    f3.markdown(f"""<div class="kpi-card kpi-retained" style="min-height:90px;">
        <div class="kpi-value">🔒 {sticky:,}</div><div class="kpi-label">Sticky Customers</div></div>""",
        unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    c1, c2 = st.columns(2)
    with c1:
        # Balance vs churn box
        fig = px.box(dff, x='ChurnLabel', y='Balance', color='ChurnLabel',
            color_discrete_map={'Churned':C2,'Retained':C1},
            title='Balance Distribution — Churned vs Retained',
            labels={'ChurnLabel':'','Balance':'Account Balance (€)'})
        clayout(fig, 320); st.plotly_chart(fig, use_container_width=True)
    with c2:
        # Credit score distribution
        fig = px.histogram(dff, x='CreditScore', color='ChurnLabel', barmode='overlay',
            nbins=30, opacity=0.72,
            color_discrete_map={'Churned':C2,'Retained':C1},
            title='Customers Distribution by Credit Score',
            labels={'CreditScore':'Credit Score','count':'No. of Customers'})
        clayout(fig, 320); st.plotly_chart(fig, use_container_width=True)

    c3, c4 = st.columns(2)
    with c3:
        ten_bal = dff.groupby('Tenure')['Balance'].count().reset_index()
        fig = px.bar(ten_bal, x='Tenure', y='Balance',
            color='Balance', color_continuous_scale=['#e3f2fd',C1],
            title='Customer Distribution by Tenure',
            labels={'Tenure':'Tenure (Years)','Balance':'Number of Customers'})
        fig.update_coloraxes(showscale=False)
        clayout(fig, 300); st.plotly_chart(fig, use_container_width=True)
    with c4:
        # Salary vs Balance mismatch
        dff2 = dff.copy()
        dff2['SalBalType'] = 'Normal'
        dff2.loc[(dff2['Balance']==0), 'SalBalType'] = 'Zero Balance'
        dff2.loc[(dff2['EstimatedSalary']<50000)&(dff2['Balance']>100000), 'SalBalType'] = 'Low Salary High Balance'
        dff2.loc[(dff2['EstimatedSalary']>100000)&(dff2['Balance']<10000), 'SalBalType'] = 'High Salary Low Balance'
        sal_counts = dff2['SalBalType'].value_counts().reset_index()
        sal_counts.columns = ['Type','Count']
        fig = px.pie(sal_counts, names='Type', values='Count', hole=0.5,
            title='Salary-Balance Mismatch Detection',
            color_discrete_sequence=[C3,C1,C4,C2])
        clayout(fig, 300); st.plotly_chart(fig, use_container_width=True)

# ═══════════════════════════════════════════════════════
# TAB 6 — GEOGRAPHY
# ═══════════════════════════════════════════════════════
with tab6:
    st.markdown('<div class="sec-header">🌍 Geographically Analysis</div>', unsafe_allow_html=True)
    c1, c2 = st.columns([1,2])
    with c1:
        for country in ['France','Spain','Germany']:
            n_c = int((dff['Geography']==country).sum())
            flag = '🇫🇷' if country=='France' else ('🇪🇸' if country=='Spain' else '🇩🇪')
            st.markdown(f"""
            <div class="country-card">
                <div class="country-card-title">{flag} Total Customers ({country})</div>
                <div class="country-card-value">{n_c:,}</div>
            </div>""", unsafe_allow_html=True)
    with c2:
        geo_ret = dff.groupby('Geography')['Exited'].agg(['sum','count']).reset_index()
        geo_ret['retention'] = (1 - geo_ret['sum']/geo_ret['count'])*100
        fig = go.Figure(go.Pie(
            labels=geo_ret['Geography'],
            values=geo_ret['retention'].round(2),
            hole=0.55, marker_colors=[C1,'#ef5350',C3],
            textinfo='label+percent'))
        fig.update_layout(title='Retention Rate by Geography', height=300,
            paper_bgcolor=BG, font=dict(color=FC), margin=dict(l=8,r=8,t=36,b=8))
        st.plotly_chart(fig, use_container_width=True)

    # Product usage by geo
    st.markdown('<div class="sec-header">📦 Total Product Usage by Geography</div>', unsafe_allow_html=True)
    c3, c4 = st.columns(2)
    with c3:
        geo_prod = dff.groupby('Geography')['NumOfProducts'].sum().reset_index()
        fig = go.Figure(go.Pie(
            labels=geo_prod['Geography'], values=geo_prod['NumOfProducts'],
            hole=0.55, marker_colors=[C1,C2,C3],
            textinfo='label+percent'))
        fig.update_layout(title='Total Product Usage by Country', height=300,
            paper_bgcolor=BG, font=dict(color=FC), margin=dict(l=8,r=8,t=36,b=8))
        st.plotly_chart(fig, use_container_width=True)
    with c4:
        geo_churn = dff.groupby('Geography')['Exited'].sum().reset_index()
        fig = px.bar(geo_churn, x='Geography', y='Exited',
            color='Geography', color_discrete_map={'France':C1,'Germany':C2,'Spain':C3},
            text='Exited', title='Churned Customers by Country',
            labels={'Exited':'Churned Customers'})
        fig.update_traces(textposition='outside')
        clayout(fig, 300); st.plotly_chart(fig, use_container_width=True)

# ── FOOTER ─────────────────────────────────────────────────────────────────────
st.markdown("<br>", unsafe_allow_html=True)
csv = dff.to_csv(index=False).encode('utf-8')
st.download_button("⬇️ Download Filtered Data as CSV", csv,
    file_name="european_bank_filtered.csv", mime='text/csv')
st.markdown("""
<div style="text-align:center;color:#90a4ae;font-size:0.78rem;margin-top:12px;padding:12px;">
    European Bank Churn Analytics Dashboard · Built with Streamlit & Plotly
</div>""", unsafe_allow_html=True)