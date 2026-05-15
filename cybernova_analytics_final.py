import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import hashlib, random, time, warnings, io
from datetime import datetime
warnings.filterwarnings("ignore")

st.set_page_config(
    page_title="CYBERNOVA ANALYTICS",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

#REFERENCE DATA
COUNTRIES  = ["Botswana","South Africa","Zimbabwe","Namibia","Zambia"]
SERVICES   = ["AI Cyber Assistant","Schedule Demo",
              "Network Security Audit","Consultation","Webinar Registration"]
INDUSTRIES = ["Financial Services","Government","Healthcare",
              "Retail","Telecommunications"]
MEMBERS    = ["Kutlo Masibi","Botho Nehemiah",
              "Karabo Takobana","Arona Kwapa", "Lentle Busang"]
MONTHS     = ["January","February","March","April","May","June",
              "July","August","September","October","November","December"]
HTTP_METHODS = ["GET","POST"]

SERVICE_REVENUE = {
    "AI Cyber Assistant":      15000,
    "Schedule Demo":            5000,
    "Network Security Audit":  30000,
    "Consultation":            20000,
    "Webinar Registration":     2000,
}
MONTHLY_TARGET = 100000
CONV_RATES = {
    "Schedule Demo":0.42,"Consultation":0.38,"Webinar Registration":0.36,
    "AI Cyber Assistant":0.25,"Network Security Audit":0.20,
}

# COLOURS 
C  = ["#1f77b4","#d62728","#2ca02c","#ff7f0e","#9467bd",
      "#17becf","#e377c2","#8c564b","#bcbd22","#7f7f7f"]

# USER CREDENTIALS
def _h(pw): return hashlib.sha256(pw.encode()).hexdigest()
USERS = {
    "ogaufi.matlho":   {"hash":_h("Manager2026!"), "role":"Manager",      "name":"Ogaufi Matlho"},
    "kutlo.masibi":    {"hash":_h("Sales2026!"),   "role":"Sales Member", "name":"Kutlo Masibi"},
    "botho.nehemiah":  {"hash":_h("Sales2026!"),   "role":"Sales Member", "name":"Botho Nehemiah"},
    "karabo.takobana": {"hash":_h("Sales2026!"),   "role":"Sales Member", "name":"Karabo Takobana"},
    "arona.kwapa":     {"hash":_h("Sales2026!"),   "role":"Sales Member", "name":"Arona Kwapa"},
    "lentle.busang":   {"hash":_h("Sales2026!"),   "role":"Sales Member", "name":"Lentle Busang"}
}

# CSS 
st.markdown("""
<style>
    /* --- 1. THE TOP GAP FIXES --- */
    /* This removes the massive white space at the top */
    [data-testid="stAppViewBlockContainer"] {
        padding-top: 0 !important;
        padding-bottom: 2rem !important;
        max-width: 95% !important;
    }

    /* This pulls the entire app up to overlap the empty header area */
    .stApp {
        margin-top: -75px !important;
    }

    /* Ensures the header doesn't block interactions or add height */
    header[data-testid="stHeader"] {
        visibility: visible !important;
        display: flex !important;
        background: transparent !important;
        height: 0px !important; 
    }

    /* --- 2. EXISTING LAYOUT OVERRIDES --- */
    .main .block-container {
        padding-top: 0 !important;
        padding-block-start: 0 !important;
        margin-top: 0 !important;
    }
    
    section[data-testid="stMainBlockContainer"] {
        padding-top: 0 !important;
    }
            
    section.main > div {
        padding-top: 0 !important;
    }         

    .stDeployButton {
        visibility: visible !important;
        display: inline-block !important;
        margin-right: 15px !important;
        margin-top: 75px !important; /* Offsets the negative margin so button stays clickable */
    }

    .stDeployButton > button {
        font-size: 20px !important;
        font-weight: 700 !important;
        padding: 0.5rem 1rem !important;
        background-color: #003366 !important;
        color: white !important;
        border-radius: 8px !important;
    }

    [data-testid="stToolbar"] {
        visibility: visible !important;
        display: flex !important;
        z-index: 1000001 !important;
        top: 80px !important; /* Moves the toolbar down so it's not off-screen */
    }

    [data-testid="stToolbar"] svg {
        fill: #111111 !important;
        transform: scale(1.6) !important;
    }

    footer, [data-testid="stStatusWidget"] {
        visibility: hidden !important;
        display: none !important;
    }

    /* --- 3. TYPOGRAPHY & SIDEBAR --- */
    html, body, [class*="css"] { font-size: 18px !important; }
    [data-testid="stMarkdownContainer"] p, 
    [data-testid="stMarkdownContainer"] li, 
    [data-testid="stMarkdownContainer"] span, 
    label { 
        font-size: 18px !important; 
    }
    
    h1 { font-size: 2.6rem !important; font-weight: 700; color: #003366 !important; }
    h2 { font-size: 1.8rem !important; font-weight: 600; color: #003366 !important; }
    h3 { font-size: 1.5rem !important; font-weight: 600; }

    [data-testid="stSidebar"] {
        background-color: #e0e0e0 !important;
        min-width: 320px !important;
        max-width: 320px !important;
        transform: none !important;
        visibility: visible !important;
        padding-top: 0 !important;
    }

    [data-testid="stSidebarContent"] {
        padding-top: 2rem !important; /* Adjust this to align sidebar text with your main content */
    }

    [data-testid="stSidebar"] * {
        color: #111111 !important;
        font-size: 22px !important;
    }

    [data-testid="stWidgetLabel"] p {
        font-size: 22px !important;
        font-weight: 600 !important;
    }

    /* --- 4. TABS & DATAFRAMES --- */
    button[data-baseweb="tab"] {
        font-size: 18px !important;
        font-weight: 600 !important;
        padding: 10px 20px !important;
    }

    button[data-baseweb="tab"][aria-selected="true"] {
        color: #003366 !important;
        border-bottom: 3px solid #003366 !important;
    }

    [data-testid="stDataFrame"] * { font-size: 22px !important; }
    
    /* --- 5. KPI CARDS --- */
    .kpi-wrap {
        display: grid; 
        grid-template-columns: repeat(5, 1fr);
        gap: 15px; 
        margin-bottom: 1.5rem;
    }
    .kpi-card {
        background: #f4f7fb; 
        border: 1px solid #c8d6e8;
        border-radius: 8px; 
        padding: 1.2rem 1rem; 
        text-align: center;
    }
    .kpi-val { font-size: 2.2rem !important; font-weight: 800; color: #003366; margin: 0; }
    .kpi-lbl { font-size: 1.1rem !important; font-weight: 600; color: #666; margin: 6px 0 0; }
</style>
""", unsafe_allow_html=True)

# PLOTLY LAYOUTS
PLOT_H  = 450
PLOT_HT = 400 

def base_layout(title="", h=PLOT_H):
    return dict(
        height=h,
        font=dict(size=17),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        hoverlabel=dict(font_size=17),
        margin=dict(l=55, r=20, t=20, b=55),
    )

def pc(fig, key, h=PLOT_H):
    """Render plotly chart."""
    st.plotly_chart(fig, use_container_width=True, key=key,
                    config={"displayModeBar":False})

# DATA GENERATION
def make_records(n):
    rows = []
    for _ in range(n):
        svc     = random.choices(SERVICES, [3,2,2,2,1])[0]
        country = random.choices(COUNTRIES,[4,3,1,1,1])[0]
        method  = random.choices(HTTP_METHODS,[4,1])[0]
        status  = random.choices([200,304,404,500],[8,1,1,1])[0]
        conv    = 1 if (status==200 and method=="GET" and
                        random.random()<CONV_RATES.get(svc,0.2)) else 0
        rows.append({
            "service":    svc,
            "country":    country,
            "member":     random.choice(MEMBERS),
            "industry":   random.choice(INDUSTRIES),
            "http_method":method,
            "status_code":str(status),
            "size_kb":    round(random.uniform(1.0,35.0),2),
            "hour":       random.randint(0,23),
            "month":      random.choice(MONTHS),
            "converted":  conv,
            "revenue":    SERVICE_REVENUE[svc]*conv,
        })
    return pd.DataFrame(rows)

@st.cache_data
def load_base():
    try:
        raw = pd.read_csv("cybernova_logs.csv")
        url_map = {
            "/ai_cyber_assistant.php":     "AI Cyber Assistant",
            "/schedule_demo.php":          "Schedule Demo",
            "/network_security_audit.php": "Network Security Audit",
            "/consultation.php":           "Consultation",
            "/webinar_registration.php":   "Webinar Registration",
        }
        raw["service"] = raw["requested_url"].map(url_map)
        raw = raw[raw["service"].isin(SERVICES)].copy()

        df = pd.DataFrame({
            "service":    raw["service"],
            "country":    raw["country"],
            "member":     raw["sales_member"],
            "industry":   raw["industry_sector"],
            "http_method":raw["http_method"],
            "status_code":raw["status_code"].astype(str),
            "size_kb":    raw["response_size_kb"].astype(float),
            "hour":       raw["hour"].astype(int),
            "month":      raw["month"],
            "converted":  raw["converted"].astype(int),
        })
        df["revenue"] = df.apply(
            lambda r: SERVICE_REVENUE.get(r["service"],0)*r["converted"], axis=1)
        df = df[df["country"].isin(COUNTRIES)]
        df = df[df["industry"].isin(INDUSTRIES)]
        return df.dropna(subset=["service"]).reset_index(drop=True)
    except FileNotFoundError:
        return make_records(800)

# MODEL
@st.cache_resource
def train_model(n_rows):
    from sklearn.ensemble import RandomForestClassifier
    from sklearn.preprocessing import LabelEncoder
    from sklearn.model_selection import train_test_split
    from sklearn.metrics import accuracy_score, classification_report

    df    = st.session_state["df_live"]
    feats = ["country","service","http_method","status_code","size_kb","hour","industry"]
    mdf   = df[feats+["converted"]].dropna().copy()
    enc   = {}
    for col in ["country","service","http_method","status_code","industry"]:
        le = LabelEncoder()
        mdf[col] = le.fit_transform(mdf[col].astype(str))
        enc[col] = le

    X = mdf[feats]; y = mdf["converted"]
    Xtr,Xte,ytr,yte = train_test_split(X,y,test_size=0.2,random_state=42,stratify=y)
    clf = RandomForestClassifier(n_estimators=100,max_depth=8,random_state=42,n_jobs=-1)
    clf.fit(Xtr,ytr)
    acc = accuracy_score(yte,clf.predict(Xte))
    rep = classification_report(yte,clf.predict(Xte),output_dict=True)
    return clf,enc,acc,rep,feats

# KPI CARDS
def kpi_cards(items):
    cards = "".join(
        f'<div class="kpi-card"><p class="kpi-val">{v}</p>'
        f'<p class="kpi-lbl">{l}</p></div>'
        for l,v in items)
    st.markdown(f'<div class="kpi-wrap">{cards}</div>', unsafe_allow_html=True)

def glbl(t):
    st.markdown(f'<p class="glbl">{t}</p>', unsafe_allow_html=True)

# LOGIN
def show_login():
    # Use columns to centre — no HTML div wrapper to avoid ghost box
    _,mid,_=st.columns([1.4,2,1.4])
    with mid:
        # Single container — no extra markdown div
        with st.container():
            st.markdown(
                '<p style="font-size:3.6rem;font-weight:900;color:#003366;'
                'text-align:center;margin-bottom:1.8rem;margin-top:3rem;'
                'letter-spacing:0.04em;line-height:1.1;">'
                '📊 CYBERNOVA<br>ANALYTICS</p>',
                unsafe_allow_html=True)
            uname=st.text_input("Username",placeholder="e.g. ogaufi.matlho",key="li_u")
            pw   =st.text_input("Password",type="password",key="li_p")
            if st.button("Log In",use_container_width=True,key="li_btn"):
                usr=USERS.get(uname.strip().lower())
                if usr and usr["hash"]==_h(pw):
                    st.session_state.update({
                        "auth":True,"uname":uname.strip().lower(),
                        "role":usr["role"],"name":usr["name"]})
                    st.rerun()
                else:
                    st.error("Incorrect username or password.")
 
        with st.expander("Demo credentials"):
            st.markdown("""
| Username | Password | Role |
|---|---|---|
| ogaufi.matlho | Manager2026! | Manager |
| kutlo.masibi | Sales2026! | Sales Member |
| botho.nehemiah | Sales2026! | Sales Member |
| karabo.takobana | Sales2026! | Sales Member |
| arona.kwapa | Sales2026! | Sales Member |
""")

# SIDEBAR
def show_sidebar(df):
    name = st.session_state.get("name", "User")
    role = st.session_state.get("role", "Staff")
    
    with st.sidebar:
        st.markdown(
            f'<p style="font-size:1.1rem!important;font-weight:700;'
            f'color:#003366;margin:0 0 2px;">📊 CYBERNOVA ANALYTICS</p>'
            f'<p style="font-size:.88rem!important;margin:0 0 12px;color:#444;">'
            f'{name} | {role}</p>',
            unsafe_allow_html=True)
        
        st.markdown("**Filters**")
        
        mo = st.selectbox("Month", ["All"] + MONTHS, index=0)
        ct = st.selectbox("Country", ["All"] + COUNTRIES, index=0)
        mb = st.selectbox("Sales Member", ["All"] + MEMBERS, index=0)
        
        st.markdown("---")
        
        if st.button("🔒 Log Out", use_container_width=True):
            for k in ["auth", "uname", "role", "name", "df_live", "last_refresh"]:
                st.session_state.pop(k, None)
            st.rerun()
            
    return mo, ct, mb


def filt(df, mo, ct, mb):
    d = df.copy()
    
    if "member" in d.columns:
        d = d[d["member"] != "Ogaufi Matlho"] 
    
    
    if mo != "All": 
        d = d[d["month"] == mo]
    if ct != "All": 
        d = d[d["country"] == ct]
    if mb != "All": 
        d = d[d["member"] == mb]
        
    return d
# PLOTLY CHART BUILDERS

def gauge_fig(value, title="Conversion Rate", max_val=100):
    """Speedometer / gauge chart."""
    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=value,
        number={"suffix":"%","font":{"size":22,"color":"#003366"}},
        gauge={
            "axis":{"range":[0,max_val],"tickwidth":1,"tickfont":{"size":12}},
            "bar":{"color":"#1f77b4","thickness":0.3},
            "steps":[
                {"range":[0,25],  "color":"#fde8e8"},
                {"range":[25,50], "color":"#fef9e7"},
                {"range":[50,75], "color":"#eafaf1"},
                {"range":[75,100],"color":"#d5f5e3"},
            ],
            "threshold":{
                "line":{"color":"#d62728","width":3},
                "thickness":0.8,"value":30,
            },
        }
    ))
    fig.update_layout(**base_layout("",PLOT_H))
    return fig

def funnel_fig(stages, values):
    """Proper funnel chart using Plotly Funnel trace."""
    fig = go.Figure(go.Funnel(
        y=stages,
        x=values,
        textinfo="value+percent initial",
        textfont={"size":13},
        marker={"color":C[:len(stages)]},
        connector={"line":{"color":"#cccccc","width":1}},
        hovertemplate="<b>%{y}</b><br>Count: %{x:,}<extra></extra>",
    ))
    fig.update_layout(**base_layout("Customer Journey Funnel", PLOT_H))
    return fig

def donut_fig(labels, values, title=""):
    """Doughnut chart with side legend."""
    fig = go.Figure(go.Pie(
        labels=labels,
        values=values,
        hole=0.45,
        marker={"colors":C[:len(labels)]},
        textinfo="percent",
        textfont={"size":20},
        hovertemplate="<b>%{label}</b><br>%{value:,} requests<br>%{percent}<extra></extra>",
    ))

    layout_settings = base_layout(title, PLOT_H)

    layout_settings.pop('legend', None)
    layout_settings.pop('margin', None)

    fig.update_layout(
        **layout_settings,
        legend=dict(
            orientation="v", yanchor="middle", y=0.5,
            xanchor="left", x=1.02, font=dict(size=20),
        ),
        margin=dict(l=20,r=110,t=10,b=20),
    )
    return fig

def hbar_fig(names, values, title="", fmt_bwp=False, h=PLOT_H):
    hover = "BWP %{x:,.0f}<extra></extra>" if fmt_bwp else "%{x:,}<extra></extra>"
    fig = go.Figure(go.Bar(
        y=names, x=values, orientation="h",
        marker_color=C[:len(names)],
        hovertemplate=f"<b>%{{y}}</b><br>{hover}",
        text=[f"BWP {v:,}" if fmt_bwp else f"{v:,}" for v in values],
        textposition="inside", textfont={"size":20,"color":"white"},
    ))
    if fmt_bwp:
        fig.update_xaxes(tickformat=",.0f",
                         tickprefix="BWP ",tickfont={"size":20})
    fig.update_layout(**base_layout(title,h),
                      yaxis={"tickfont":{"size":20}},
                      xaxis={"tickfont":{"size":20}})
    return fig

def vbar_fig(names, values, title="", fmt_bwp=False, h=PLOT_H):
    hover = "BWP %{y:,.0f}<extra></extra>" if fmt_bwp else "%{y:,}<extra></extra>"
    fig = go.Figure(go.Bar(
        x=names, y=values,
        marker_color=C[:len(names)],
        hovertemplate=f"<b>%{{x}}</b><br>{hover}",
    ))
    if fmt_bwp:
        fig.update_yaxes(tickformat=",.0f", tickprefix="BWP ")
    fig.update_layout(
        **base_layout(title,h),
        xaxis={"tickangle":-35,"tickfont":{"size":20}},
        yaxis={"tickfont":{"size":20}},
    )
    return fig

def line_fig(x, y, title="", target=None, color=None, h=PLOT_H):
    col = color or C[0]
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=x, y=y, mode="lines+markers",
        line={"color":col,"width":2.5},
        marker={"size":7},
        fill="tozeroy", fillcolor=f"rgba{tuple(list(bytes.fromhex(col.lstrip('#')))+[38,])}",
        hovertemplate="<b>%{x}</b><br>BWP %{y:,}<extra></extra>" if target else
                      "<b>%{x}</b><br>%{y:,}<extra></extra>",
        name="Actual",
    ))
    if target is not None:
        fig.add_hline(y=target,line_dash="dash",line_color="#d62728",
                      annotation_text=f"Target: BWP {target:,}",
                      annotation_font_size=20,
                      annotation_font_color="#111111",
                      annotation_bgcolor="rgba(255,255,255,0.88)",
                      annotation_bordercolor="#d62728",
                      annotation_borderwidth=1,
                      annotation_position="bottom right")
    fig.update_layout(
        **base_layout(title,h),
        xaxis={"tickangle":-35,"tickfont":{"size":20}},
        yaxis={"tickfont":{"size":20},
               "tickformat":",.0f",
               "tickprefix":"BWP " if target else ""},
        showlegend=False,
    )
    return fig

def combo_bar_line(names, bar_vals, line_vals,
                   bar_name="Revenue (BWP)", line_name="Conv. Rate (%)",
                   title="", h=PLOT_H):
    """Bar + line on twin y-axes."""
    fig = make_subplots(specs=[[{"secondary_y":True}]])
    fig.add_trace(go.Bar(
        x=names, y=bar_vals,
        name=bar_name,
        marker_color=C[0],
        hovertemplate="<b>%{x}</b><br>BWP %{y:,}<extra></extra>",
    ), secondary_y=False)
    fig.add_trace(go.Scatter(
        x=names, y=line_vals,
        name=line_name,
        mode="lines+markers",
        line={"color":C[1],"width":2.5},
        marker={"size":8},
        hovertemplate="<b>%{x}</b><br>%{y:.1f}%<extra></extra>",
    ), secondary_y=True)
    fig.update_yaxes(title_text=bar_name, tickformat=",.0f",
                     tickprefix="BWP ", secondary_y=False,
                     tickfont={"size":20})
    fig.update_yaxes(title_text=line_name, ticksuffix="%",
                     secondary_y=True, tickfont={"size":20})

    layout_settings = base_layout(title, h)
    layout_settings.pop('legend', None)
    layout_settings.pop('margin', None) 

    fig.update_layout(
        **layout_settings,
        xaxis={"tickangle":-35,"tickfont":{"size":20}},
        legend={"font":{"size":20},"orientation":"h",
                "yanchor":"bottom","y":1.02,"xanchor":"right","x":1},
        margin=dict(l=40, r=20, t=10, b=40),
    )
    return fig

def grouped_bar_fig(names, vals1, vals2, name1, name2, title="", h=PLOT_H):
    fig = go.Figure()
    fig.add_trace(go.Bar(x=names,y=vals1,name=name1,marker_color=C[0],
                         hovertemplate=f"<b>%{{x}}</b><br>{name1}: %{{y:,}}<extra></extra>"))
    fig.add_trace(go.Bar(x=names,y=vals2,name=name2,marker_color=C[2],
                         hovertemplate=f"<b>%{{x}}</b><br>{name2}: %{{y:,}}<extra></extra>"))
    fig.update_layout(
        **base_layout(title,h),
        barmode="group",
        xaxis={"tickangle":-35,"tickfont":{"size":20}},
        yaxis={"tickfont":{"size":20}},
        legend={"font":{"size":20}},
    )
    return fig

def scatter_fig(df, xcol, ycol, color_col, title="", h=PLOT_H):
    fig = px.scatter(df, x=xcol, y=ycol, color=color_col,
                     color_discrete_sequence=C,
                     hover_data={xcol:True,ycol:True,color_col:True})
    fig.update_traces(marker={"size":9})
    fig.update_layout(
        **base_layout(title,h),
        xaxis={"tickangle":-35,"tickfont":{"size":20}},
        yaxis={"tickfont":{"size":20}},
        legend={"font":{"size":20}},
    )
    return fig

# 1: EXECUTIVE OVERVIEW

def tab_executive(df):
    total   = len(df)
    conv    = int(df["converted"].sum())
    rate    = round(conv/total*100,1) if total else 0
    revenue = int(df["revenue"].sum())
    top_mkt = df["country"].value_counts().idxmax() if total else "—"

    kpi_cards([
        ("Total Interactions",     f"{total:,}"),
        ("Confirmed Enquiries",    f"{conv:,}"),
        ("Overall Conversion Rate",f"{rate}%"),
        ("Total Revenue (BWP)",    f"BWP {revenue:,}"),
        ("Top Market",             top_mkt),
    ])

    # Row 1: Gauge | Funnel | Doughnut
    c1,c2,c3 = st.columns(3)

    with c1:
        glbl("Conversion Rate")
        pc(gauge_fig(rate,"Conversion Rate (%)"), "g_gauge")

    with c2:
        glbl("🔽 Customer Journey Funnel")
        views    = total
        enquired = int((df["status_code"]=="200").sum())
        closed   = conv
        pc(funnel_fig(
            ["Page Views", "Enquiries", "Confirmed Sales"],
            [views, enquired, closed]
        ), "g_funnel")
        st.markdown("""
            <p style='text-align:center; font-size:16px; font-weight:600; color:#003366; margin-top:-10px;'>
                Page Views ➔ Enquiries ➔ Confirmed Sales
            </p>
        """, unsafe_allow_html=True)

    with c3:
        glbl("Geographic Distribution")
        bc = df["country"].value_counts().reindex(COUNTRIES,fill_value=0)
        pc(donut_fig(bc.index.tolist(),bc.values.tolist(),
                     "Requests by Country"),"g_donut")

    # Row 2: Revenue by service combo | Revenue by country | Top services+revenue 
    c4,c5,c6 = st.columns(3)

    with c4:
        glbl("Revenue & Conversion by Service")
        sc = (df.groupby("service")
                .agg(revenue=("revenue","sum"),
                     req=("converted","count"),
                     enq=("converted","sum"))
                .assign(rate=lambda x:(x["enq"]/x["req"]*100).round(1))
                .reset_index().sort_values("revenue",ascending=False))
        pc(combo_bar_line(sc["service"].tolist(),
                          sc["revenue"].tolist(),
                          sc["rate"].tolist(),
                          title="Revenue & Conversion Rate by Service"),"g_combo_svc")

    with c5:
        glbl("Revenue by Country (BWP)")
        rv_c = (df.groupby("country")["revenue"].sum()
                  .reindex(COUNTRIES,fill_value=0)
                  .sort_values(ascending=True).reset_index())
        rv_c.columns = ["country","revenue"]
        pc(hbar_fig(rv_c["country"].tolist(),rv_c["revenue"].tolist(),
                    "Revenue by Country",fmt_bwp=True),"g_rev_ctry")

    with c6:
        glbl("Top Services + Revenue")
        sv = (df.groupby("service")
                .agg(interactions=("converted","count"),
                     revenue=("revenue","sum"))
                .sort_values("interactions",ascending=True).reset_index())
        pc(combo_bar_line(sv["service"].tolist(),
                          sv["revenue"].tolist(),
                          (sv["interactions"]/sv["interactions"].sum()*100).round(1).tolist(),
                          bar_name="Revenue (BWP)",
                          line_name="% of Interactions",
                          title="Top Services: Revenue & Share"),"g_top_svc")

# 2: SALES TEAM OVERVIEW

def tab_team(df):
    st.markdown("Sales Team Overview")

    tm = (df.groupby("member")
            .agg(interactions=("converted","count"),
                 enquiries=("converted","sum"),
                 revenue=("revenue","sum"))
            .assign(conv_rate=lambda x:(x["enquiries"]/x["interactions"]*100).round(1))
            .reset_index().sort_values("revenue",ascending=False))

    # Summary table
    disp = tm.copy()
    disp["revenue"]   = disp["revenue"].apply(lambda x:f"BWP {x:,}")
    disp["conv_rate"] = disp["conv_rate"].apply(lambda x:f"{x:.1f}%")
    disp.columns = ["Member","Interactions","Enquiries","Revenue","Conv. Rate"]
    st.dataframe(disp.reset_index(drop=True),use_container_width=True,height=220)

    st.markdown("---")

    # Row 1: Revenue vs target | Interactions vs Enquiries
    c1,c2 = st.columns(2)

    with c1:
        glbl("Revenue vs Target by Member (BWP)")
        fig1 = go.Figure()
        tm_s = tm.sort_values("revenue",ascending=True)
        fig1.add_trace(go.Bar(
            y=tm_s["member"], x=tm_s["revenue"], orientation="h",
            marker_color=C[:len(tm_s)],
            hovertemplate="<b>%{y}</b><br>BWP %{x:,}<extra></extra>",
            name="Revenue",
        ))
        fig1.add_vline(x=MONTHLY_TARGET,line_dash="dash",line_color="#d62728",
                       annotation_text=f"Target: BWP {MONTHLY_TARGET:,}",
                       annotation_font_size=17,
                       annotation_font_color="#111111",
                       annotation_bgcolor="rgba(255,255,255,0.88)",
                       annotation_bordercolor="#d62728",
                       annotation_borderwidth=1)
        fig1.update_xaxes(tickformat=",.0f",tickprefix="BWP ",tickfont={"size":20})
        fig1.update_yaxes(tickfont={"size":20})
        fig1.update_layout(**base_layout("Revenue vs Target",PLOT_H),showlegend=False)
        pc(fig1,"t_rev_target")

    with c2:
        glbl("Interactions vs Enquiries by Member")
        pc(grouped_bar_fig(
            tm["member"].tolist(),
            tm["interactions"].tolist(),
            tm["enquiries"].tolist(),
            "Interactions","Enquiries",
            "Interactions vs Confirmed Enquiries"
        ),"t_grp")

    # Row 2: Revenue + conv combo | Top services + revenue
    c3,c4 = st.columns(2)

    with c3:
        glbl("Revenue & Conversion Rate by Member")
        pc(combo_bar_line(
            tm["member"].tolist(),
            tm["revenue"].tolist(),
            tm["conv_rate"].tolist(),
            title="Revenue & Conversion Rate"
        ),"t_combo")

    with c4:
        glbl(" Top Services + Revenue (Team)")
        sv_t = (df.groupby("service")
                  .agg(interactions=("converted","count"),
                       revenue=("revenue","sum"))
                  .sort_values("interactions",ascending=True).reset_index())
        pc(combo_bar_line(
            sv_t["service"].tolist(),
            sv_t["revenue"].tolist(),
            (sv_t["interactions"]/sv_t["interactions"].sum()*100).round(1).tolist(),
            bar_name="Revenue (BWP)", line_name="% of Interactions",
            title="Top Services: Revenue & Share"
        ),"t_top_svc")

# 3: INDIVIDUAL PERFORMANCE

def tab_individual(df):
    st.markdown("Individual Performance")

    sel = st.selectbox("Select Sales Member", MEMBERS, key="ind_sel")
    mdf = df[df["member"]==sel].copy()
    mt  = len(mdf); mc = int(mdf["converted"].sum())
    mr  = round(mc/mt*100,1) if mt else 0
    mv  = int(mdf["revenue"].sum())

    kpi_cards([
        ("Interactions",    f"{mt:,}"),
        ("Enquiries",       f"{mc:,}"),
        ("Conversion Rate", f"{mr}%"),
        ("Revenue (BWP)",   f"BWP {mv:,}"),
        ("Target (BWP)",    f"BWP {MONTHLY_TARGET:,}"),
    ])

    # Row 1: Sales over time vs target | Sales by country
    c1,c2 = st.columns(2)

    with c1:
        glbl(f"{sel} — Revenue Over Time vs Target (BWP)")
        mo_m = (mdf.groupby("month")["revenue"].sum()
                   .reindex(MONTHS,fill_value=0).reset_index())
        mo_m.columns = ["month","revenue"]
        pc(line_fig(mo_m["month"].tolist(), mo_m["revenue"].tolist(),
                    f"{sel} — Revenue by Month",
                    target=MONTHLY_TARGET),"i_rev_time")

    with c2:
        glbl(f"{sel} — Revenue by Country (BWP)")
        rv_c = (mdf.groupby("country")["revenue"].sum()
                   .reindex(COUNTRIES,fill_value=0).reset_index()
                   .sort_values("revenue",ascending=True))
        rv_c.columns = ["country","revenue"]
        pc(hbar_fig(rv_c["country"].tolist(), rv_c["revenue"].tolist(),
                    f"{sel} — Revenue by Country", fmt_bwp=True),"i_ctry")

    # Row 2: Top services + revenue combo | Enquiries by sector
    c3,c4 = st.columns(2)

    with c3:
        glbl(f"{sel} — Top Services + Revenue")
        sv_i = (mdf.groupby("service")
                   .agg(interactions=("converted","count"),
                        revenue=("revenue","sum"))
                   .sort_values("interactions",ascending=True).reset_index())
        pc(combo_bar_line(
            sv_i["service"].tolist(),
            sv_i["revenue"].tolist(),
            (sv_i["interactions"]/sv_i["interactions"].sum()*100).round(1).tolist() if mt else [0]*len(sv_i),
            bar_name="Revenue (BWP)", line_name="% of Interactions",
            title=f"{sel} — Services"
        ),"i_top_svc")

    with c4:
        glbl(f"{sel} — Enquiries by Industry Sector")
        ind_m = (mdf.groupby("industry")["converted"].sum()
                    .reindex(INDUSTRIES,fill_value=0).reset_index()
                    .sort_values("converted",ascending=True))
        ind_m.columns = ["industry","enquiries"]
        pc(hbar_fig(ind_m["industry"].tolist(), ind_m["enquiries"].tolist(),
                    f"{sel} — by Sector"),"i_ind")

# 4: CONVERSION PREDICTION

def tab_pred(full_df):
    n_rows = len(full_df)
    clf,enc,acc,rep,feats = train_model(n_rows)

    kpi_cards([
        ("Model Accuracy",    f"{acc*100:.1f}%"),
        ("Precision",         f"{rep['1']['precision']*100:.1f}%"),
        ("Recall",            f"{rep['1']['recall']*100:.1f}%"),
        ("Training Records",  f"{n_rows:,}"),
        ("Features Used",     "7"),
    ])

    st.markdown("---")

    # form + feature importance
    c1,c2 = st.columns([1.1,1])

    with c1:
        st.markdown("**Predict Conversion Likelihood**")
        pc_sel  = st.selectbox("Country",         COUNTRIES,   key="pp_c")
        ps_sel  = st.selectbox("Service Page",    SERVICES,    key="pp_s")
        pm_sel  = st.selectbox("HTTP Method",     ["GET","POST"],key="pp_m")
        pi_sel  = st.selectbox("Industry Sector", INDUSTRIES,  key="pp_i")
        pst_sel = st.selectbox("Status Code",     [200,304,404,500],key="pp_st")
        pk_sel  = st.slider("Response Size (KB)", 1.0,35.0,10.0,0.5,key="pp_kb")
        ph_sel  = st.slider("Hour of Day",        0,23,12,key="pp_h")

        if st.button("Predict",use_container_width=True,key="pred_btn"):
            try:
                row = {
                    "country":    enc["country"].transform([pc_sel])[0],
                    "service":    enc["service"].transform([ps_sel])[0],
                    "http_method":enc["http_method"].transform([pm_sel])[0],
                    "status_code":enc["status_code"].transform([str(pst_sel)])[0],
                    "size_kb":    pk_sel,
                    "hour":       ph_sel,
                    "industry":   enc["industry"].transform([pi_sel])[0],
                }
                prob = clf.predict_proba(pd.DataFrame([row])[feats])[0][1]
                if prob>=0.5:
                    st.success(f"✅ Conversion **Likely** — {prob*100:.1f}%")
                else:
                    st.warning(f"⚠️ Conversion **Unlikely** — {prob*100:.1f}%")

                # Probability bar
                fig_pb = go.Figure()
                fig_pb.add_trace(go.Bar(
                    x=[prob*100], y=[""],
                    orientation="h",
                    marker_color="#2ca02c" if prob>=0.5 else "#d62728",
                    hovertemplate=f"{prob*100:.1f}%<extra></extra>",
                    width=0.4,
                ))
                fig_pb.add_trace(go.Bar(
                    x=[(1-prob)*100], y=[""],
                    orientation="h",
                    marker_color="#eeeeee",
                    hovertemplate=f"{(1-prob)*100:.1f}% unlikely<extra></extra>",
                    width=0.4,
                ))
                fig_pb.add_vline(x=50,line_dash="dash",line_color="#555")
                fig_pb.update_layout(
                    barmode="stack",height=80,
                    margin=dict(l=0,r=0,t=10,b=20),
                    showlegend=False,
                    xaxis={"range":[0,100],"ticksuffix":"%","tickfont":{"size":20}},
                    yaxis={"visible":False},
                    paper_bgcolor="rgba(0,0,0,0)",
                    plot_bgcolor="rgba(0,0,0,0)",
                )
                st.plotly_chart(fig_pb,use_container_width=True,
                                config={"displayModeBar":False},key="prob_bar")
            except Exception as e:
                st.error(f"Error: {e}")

    with c2:
        st.markdown("**Feature Importance**")
        st.caption("Factors most influencing conversion likelihood.")
        imps = pd.DataFrame({"Feature":feats,"Importance":clf.feature_importances_}
                            ).sort_values("Importance",ascending=True)
        fig_fi = go.Figure(go.Bar(
            y=imps["Feature"],
            x=imps["Importance"],
            orientation="h",
            marker_color=C[:len(feats)],
            hovertemplate="<b>%{y}</b><br>Score: %{x:.3f}<extra></extra>",
            text=[f"{v:.3f}" for v in imps["Importance"]],
            textposition="inside",
            textfont={"size":15,"color":"white"},
        ))
        fig_fi.update_layout(
            **base_layout("Feature Importance — Conversion Model", 430),
            xaxis={"tickfont":{"size":20}},
            yaxis={"tickfont":{"size":20}},
        )
        pc(fig_fi,"fi_chart")

# 5: EXPORT

def tab_export(df, full_df):
    st.markdown("### 📥 Export Findings")
    st.caption("Download filtered data, chart data, or a full summary report for use in presentations and management meetings.")
    st.markdown("---")

    st.markdown("#### Raw Interaction Data")
    st.caption("Downloads all interaction records matching the current sidebar filters.")
    export_df = df.copy()
    export_df["revenue"]   = export_df["revenue"].apply(lambda x: f"BWP {x:,}")
    export_df["converted"] = export_df["converted"].map({1:"Yes", 0:"No"})
    csv_bytes = export_df.to_csv(index=False).encode("utf-8")
    st.download_button(label="⬇️  Download Interaction Data (CSV)", data=csv_bytes,
        file_name="cybernova_interactions.csv", mime="text/csv",
        use_container_width=True, key="dl_csv")

    st.markdown("---")
    st.markdown("#### Team Summary Report")
    st.caption("Key performance metrics per sales member — ready for board reports and management meetings.")
    tm = (df.groupby("member")
            .agg(interactions=("converted","count"), enquiries=("converted","sum"), revenue=("revenue","sum"))
            .assign(conv_rate=lambda x:(x["enquiries"]/x["interactions"]*100).round(1),
                    target=MONTHLY_TARGET,
                    vs_target=lambda x: x["revenue"] - MONTHLY_TARGET)
            .reset_index().sort_values("revenue",ascending=False))
    disp = tm.copy()
    disp["revenue"]   = disp["revenue"].apply(lambda x: f"BWP {x:,}")
    disp["target"]    = disp["target"].apply(lambda x: f"BWP {x:,}")
    disp["vs_target"] = disp["vs_target"].apply(lambda x: f"+BWP {x:,}" if x>=0 else f"-BWP {abs(x):,}")
    disp["conv_rate"] = disp["conv_rate"].apply(lambda x: f"{x:.1f}%")
    disp.columns = ["Member","Interactions","Enquiries","Revenue (BWP)","Conv. Rate","Monthly Target","vs Target"]
    st.dataframe(disp.reset_index(drop=True), use_container_width=True, height=240)
    sum_csv = disp.to_csv(index=False).encode("utf-8")
    st.download_button(label="⬇️  Download Team Summary (CSV)", data=sum_csv,
        file_name="cybernova_team_summary.csv", mime="text/csv",
        use_container_width=True, key="dl_sum_csv")

    st.markdown("---")
    st.markdown("#### Service Revenue Breakdown")
    st.caption("Revenue and conversion performance per service — for sales and marketing planning.")
    sc = (df.groupby("service")
            .agg(interactions=("converted","count"), enquiries=("converted","sum"), revenue=("revenue","sum"))
            .assign(conv_rate=lambda x:(x["enquiries"]/x["interactions"]*100).round(1))
            .reset_index().sort_values("revenue",ascending=False))
    sc_disp = sc.copy()
    sc_disp["revenue"]   = sc_disp["revenue"].apply(lambda x: f"BWP {x:,}")
    sc_disp["conv_rate"] = sc_disp["conv_rate"].apply(lambda x: f"{x:.1f}%")
    sc_disp.columns = ["Service","Interactions","Enquiries","Revenue (BWP)","Conv. Rate"]
    st.dataframe(sc_disp.reset_index(drop=True), use_container_width=True, height=240)
    svc_csv = sc_disp.to_csv(index=False).encode("utf-8")
    st.download_button(label="⬇️  Download Service Breakdown (CSV)", data=svc_csv,
        file_name="cybernova_service_breakdown.csv", mime="text/csv",
        use_container_width=True, key="dl_svc_csv")

    st.markdown("---")
    st.markdown("#### Geographic Revenue Breakdown")
    st.caption("Revenue and interaction volume per market — for geographic expansion planning.")
    geo = (df.groupby("country")
             .agg(interactions=("converted","count"), enquiries=("converted","sum"), revenue=("revenue","sum"))
             .assign(conv_rate=lambda x:(x["enquiries"]/x["interactions"]*100).round(1))
             .reset_index().sort_values("revenue",ascending=False))
    geo_disp = geo.copy()
    geo_disp["revenue"]   = geo_disp["revenue"].apply(lambda x: f"BWP {x:,}")
    geo_disp["conv_rate"] = geo_disp["conv_rate"].apply(lambda x: f"{x:.1f}%")
    geo_disp.columns = ["Country","Interactions","Enquiries","Revenue (BWP)","Conv. Rate"]
    st.dataframe(geo_disp.reset_index(drop=True), use_container_width=True, height=220)
    geo_csv = geo_disp.to_csv(index=False).encode("utf-8")
    st.download_button(label="⬇️  Download Geographic Breakdown (CSV)", data=geo_csv,
        file_name="cybernova_geographic_breakdown.csv", mime="text/csv",
        use_container_width=True, key="dl_geo_csv")

    st.markdown("---")
    st.markdown("#### Full Excel Workbook")
    st.caption("All four reports in a single Excel file with separate sheets — ready for board presentations.")
    buf = io.BytesIO()
    with pd.ExcelWriter(buf, engine="openpyxl") as writer:
        export_df.to_excel(writer, sheet_name="Interactions", index=False)
        disp.to_excel(writer, sheet_name="Team Summary", index=False)
        sc_disp.to_excel(writer, sheet_name="Services", index=False)
        geo_disp.to_excel(writer, sheet_name="Geography", index=False)
    buf.seek(0)
    st.download_button(label="⬇️  Download Full Report (Excel Workbook)", data=buf.getvalue(),
        file_name="cybernova_full_report.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        use_container_width=True, key="dl_xlsx")



#  MAIN
def main():
    if "auth" not in st.session_state:
        st.session_state["auth"] = False

    if not st.session_state["auth"]:
        show_login()
        return

    # Initialise live data
    if "df_live" not in st.session_state:
        st.session_state["df_live"]      = load_base()
        st.session_state["last_refresh"] = time.time()

    # Append live records every 5 seconds
    now = time.time()
    if now - st.session_state.get("last_refresh",0) >= 5:
        new_rows = make_records(random.randint(5,12))
        st.session_state["df_live"] = pd.concat(
            [st.session_state["df_live"], new_rows],
            ignore_index=True
        ).tail(6000)
        st.session_state["last_refresh"] = now

    full_df = st.session_state["df_live"]

    # Sidebar
    mo,ct,mb = show_sidebar(full_df)
    df = filt(full_df,mo,ct,mb)

    if len(df)==0:
        st.warning("No data matches the current filters.")
        st.stop()

    # Top tabs
    tabs = st.tabs([
        "Executive Overview",
        "Sales Team Overview",
        "Individual Performance",
        "Conversion Prediction",
        "Export",
    ])

    with tabs[0]: tab_executive(df)
    with tabs[1]: tab_team(df)
    with tabs[2]: tab_individual(df)
    with tabs[3]: tab_pred(full_df)
    with tabs[4]: tab_export(df, full_df)

    # Auto-refresh
    time.sleep(5)
    st.rerun()

if __name__=="__main__":
    main()