import streamlit as st

ICONS = [  # Lucide-style outlines, in navigation order
 "<path d='m3 10 9-7 9 7v11h-6v-7H9v7H3z'/>",
 "<circle cx='9' cy='7' r='4'/><path d='M3 21v-2a4 4 0 0 1 4-4h4a4 4 0 0 1 4 4v2M16 3a4 4 0 0 1 0 8M21 21v-2a4 4 0 0 0-3-4'/>",
 "<circle cx='12' cy='12' r='10'/><circle cx='12' cy='12' r='6'/><circle cx='12' cy='12' r='2'/>",
 "<path d='m3 11 18-5v12L3 14zM11.6 16.8a3 3 0 1 1-5.8-1.6'/>",
 "<rect x='3' y='4' width='18' height='18' rx='2'/><path d='M16 2v4M8 2v4M3 10h18'/>",
 "<path d='m22 2-7 20-4-9-9-4zM22 2 11 13'/>",
 "<path d='M3 3v18h18M18 17V9M13 17V5M8 17v-3'/>",
 "<path d='M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z'/>",
 "<path d='M4 21v-7M4 10V3M12 21v-9M12 8V3M20 21v-5M20 12V3M1 14h6M9 8h6M17 16h6'/>"]

def styles():
    css = """@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');
html,body,h1,h2,h3,p,label,button,input,textarea{font-family:Inter,sans-serif!important;color:#172033}
.stApp{background:#F8F9FB}.block-container{padding-top:3.5rem;max-width:1440px}
h1{font-size:1.6rem!important}h3{font-size:1rem!important}
[data-testid="stSidebar"]{background:#fff;border-right:1px solid #E5E7EB}
[data-testid="stSidebar"] [role="radiogroup"] label{width:100%;padding:7px 10px;border-radius:6px}
[data-testid="stSidebar"] [role="radiogroup"] label>div:first-child:not(:only-child){display:none}
[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked){background:#F0EEFC}
[data-testid="stSidebar"] [role="radiogroup"] label::before{content:'';width:16px;height:16px;margin-right:10px;flex:none;background:#475067}
[class*="st-key-card"]{background:#fff;border-radius:8px;box-shadow:0 1px 3px rgba(16,24,40,.06)}
.stButton button,.stDownloadButton button,.stFormSubmitButton button{border-radius:6px}
button[kind^="primary"] p{color:#fff}
.kpi span{font-size:.8rem;color:#667085}.kpi b{display:block;font-size:1.55rem}.up{color:#067647!important}.down{color:#B42318!important}"""
    for i, p in enumerate(ICONS, 1):
        u = f"url(\"data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='black' stroke-width='2'%3E{p.replace('<', '%3C').replace('>', '%3E')}%3C/svg%3E\")"
        css += f'[data-testid="stSidebar"] [role="radiogroup"] label:nth-of-type({i})::before{{-webkit-mask:{u} center/contain no-repeat;mask:{u} center/contain no-repeat}}'
    st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)

def card(key):
    return st.container(border=True, key=f"card_{key}")

def kpi(col, key, label, value, prev, pct=False):
    text = "–" if value is None else f"{value:.1f}%" if pct else f"{value:,}"
    note, cls = "No prior data", ""
    if value is not None and prev is not None and (pct or prev):
        d = value - prev if pct else (value - prev) / prev * 100
        note = f"{'▲' if d >= 0 else '▼'} {abs(d):.1f}{' pts' if pct else '%'} vs previous"
        cls = "up" if d >= 0 else "down"
    with col, card(key):
        st.markdown(f"<div class='kpi'><span>{label}</span><b>{text}</b><span class='{cls}'>{note}</span></div>", unsafe_allow_html=True)

def chart(fig, key, title):
    fig.update_layout(title=title, template="plotly_white", height=300, margin=dict(l=8, r=8, t=44, b=8), font=dict(family="Inter", color="#172033"), legend=dict(orientation="h"), colorway=["#5B4BC4", "#98A2B3", "#1D2939", "#B7AEE8"])
    with card(key):
        st.plotly_chart(fig, width="stretch", key=key)

def table(df, **kw):
    st.dataframe(df, hide_index=True, width="stretch", **kw)
