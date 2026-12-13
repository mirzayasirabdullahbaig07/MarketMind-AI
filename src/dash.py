"""Overview components matching the reference design. User data is escaped."""
from datetime import date, timedelta
from html import escape
from urllib.parse import quote
import pandas as pd
import streamlit as st

P = {"users": "<circle cx='9' cy='8' r='3.5'/><path d='M3 20v-1a6 6 0 0 1 12 0v1M16 5a3.5 3.5 0 0 1 0 7M18 14a5 5 0 0 1 3 5'/>",
     "check": "<circle cx='12' cy='12' r='9'/><path d='m8 12 3 3 5-6'/>", "trend": "<path d='m3 17 6-6 4 4 8-8M15 7h6v6'/>",
     "money": "<circle cx='12' cy='12' r='9'/><path d='M15 9c-1-2-6-2-6 0s6 2 6 5-5 3-6 1M12 5v14'/>", "bars": "<path d='M4 20v-7M10 20V4M16 20v-11M22 20H2'/>",
     "funnel": "<path d='M3 4h18l-7 8v7l-4 2v-9z'/>", "spark": "<path d='m10 4 2 6 6 2-6 2-2 6-2-6-6-2 6-2zM19 3v4M17 5h4'/>",
     "bulb": "<path d='M9 18h6M10 21h4M8 14a6 6 0 1 1 8 0l-1 2H9z'/>"}

def img(body, box="0 0 24 24", cls="ic", attrs="fill='none' stroke='#5B3DF5' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'"):
    svg = f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='{box}' {attrs}>{body}</svg>"
    return f"<img class='{cls}' alt='' src=\"data:image/svg+xml,{quote(svg)}\">"

def spark(vals):
    lo, hi = min(vals), max(vals)
    pts = " ".join(f"{i * 20},{44 - (v - lo) / ((hi - lo) or 1) * 36:.0f}" for i, v in enumerate(vals))
    return img(f"<polygon points='0,48 {pts} 100,48' fill='#5B3DF5' opacity='.09'/><polyline points='{pts}' fill='none' stroke='#5B3DF5' stroke-width='2'/>", "0 0 100 48", "spark", "")

def series(leads, camps, days):
    d, s, out = pd.to_datetime(leads.created), pd.to_datetime(camps.started), [[], [], [], []]
    start = pd.Timestamp(date.today() - timedelta(days=days))
    for i in range(6):
        lo, hi = start + pd.Timedelta(days=days * i / 6), start + pd.Timedelta(days=days * (i + 1) / 6)
        x, c = leads[(d > lo) & (d <= hi)], camps[(s > lo) & (s <= hi)]
        vals = [len(x), int(x.status.isin(["Qualified", "Won"]).sum()), (x.status == "Won").mean() if len(x) else 0,
                c.revenue.sum() / c.spend.sum() - 1 if c.spend.sum() else (out[3][-1] if out[3] else 0)]
        for o, v in zip(out, vals):
            o.append(v)
    return out

def kpis(now, before, sparks, days=30):
    cards, vs = "", "vs last month" if days == 30 else "vs previous"
    for i, ((label, v), s) in enumerate(zip(now.items(), sparks)):
        prev, pct, note = before[label], i > 1, "No prior data"
        if v is not None and prev is not None and (pct or prev):
            d = v - prev if pct else (v - prev) / prev * 100
            note = f"<span class='{'up' if d >= 0 else 'down'}'>{'↑' if d >= 0 else '↓'} {d:+.1f}{'%' if not pct else ' pts'}</span> {vs}"
        final = "–" if v is None else f"{v:.1f}%" if pct else f"{v:,}"
        icon = img(P[["users", "check", "trend", "money"][i]])
        cards += f"<div class='kpi'><div><p><i>{icon}</i>{label.title().replace('Roi', 'ROI')}</p><b data-v='{'' if v is None else v}' data-p='{int(pct)}'>{final}</b><small>{note}</small></div>{spark(s)}</div>"
    st.html(f"""<div class='kpis'>{cards}</div><script>
if(!matchMedia('(prefers-reduced-motion: reduce)').matches)document.querySelectorAll('.kpi').forEach(c=>{{
 c.onmousemove=e=>{{const r=c.getBoundingClientRect();c.style.transform=`perspective(700px) rotateX(${{-(e.clientY-r.top-r.height/2)/20}}deg) rotateY(${{(e.clientX-r.left-r.width/2)/40}}deg) translateY(-3px)`}};
 c.onmouseleave=()=>c.style.transform='';
 const b=c.querySelector('b'),v=parseFloat(b.dataset.v),end=b.textContent,t0=performance.now();if(isNaN(v))return;
 const step=t=>{{const k=Math.max(0,Math.min((t-t0)/900,1)),n=v*(1-Math.pow(1-k,3));b.textContent=k==1?end:b.dataset.p=='1'?n.toFixed(1)+'%':Math.round(n).toLocaleString('en-US');if(k<1)requestAnimationFrame(step)}};requestAnimationFrame(step)}});
</script>""", unsafe_allow_javascript=True)

def title(icon, text):
    st.html(f"<div class='title'>{img(P[icon])}{text}</div>")

def funnel(stages):
    total = stages[0][1] or 1
    shapes = "".join(f"<polygon points='{i*30},{i*44} {380-i*30},{i*44} {350-i*30},{i*44+42} {30+i*30},{i*44+42}' fill='{c}'/>"
                     for i, c in enumerate(["#5B3DF5", "#8E7CF4", "#B4A8F8", "#DAD4FC"]))
    legend = "".join(f"<div><span>● &nbsp;{n}</span><b>{v:,}<small>{f'{v/total:.1%}' if i else '&nbsp;'}</small></b></div>" for i, (n, v) in enumerate(stages))
    st.html(f"<div class='funnel'>{img(shapes, '0 0 380 174', 'cone', '')}<section>{legend}</section></div>")

def insights(items):
    cells = "".join(f"<div><i>{img(P[k])}</i><span><h5>{escape(t)}</h5><p>{escape(s)}</p></span></div>" for k, (t, s) in zip(["trend", "users", "bulb"], items))
    st.html(f"<div class='strip'><div>{img(P['spark'])}<span><h4>AI Insights</h4><p>Calculated from your business data.</p></span></div>{cells}</div>")

def recent(df):
    badge = {"Qualified": "g", "Won": "g", "Contacted": "v", "Lost": "r", "New": "n"}
    rows = ""
    for _, x in df.iterrows():
        ini = "".join(w[0] for w in x["name"].split()[:2]).upper()
        when = pd.to_datetime(x.last_activity)
        stamp = f"{when:%b %d, %Y}" + (f" • {when:%I:%M %p}" if when.hour else "")
        rows += f"<tr><td><i>{escape(ini)}</i>{escape(x['name'])}</td><td>{escape(x.company or '')}</td><td>{x.probability*100:.0f}</td><td><em class='{badge[x.status]}'>{'Engaged' if x.status == 'Contacted' else x.status}</em></td><td>{escape(x.source)}</td><td>{stamp}</td><td>⋯</td></tr>"
    st.html(f"<div class='tbl'><table><tr><th>Name</th><th>Company</th><th>Score</th><th>Status</th><th>Source</th><th>Date</th><th></th></tr>{rows}</table></div>")

CSS = """
.stApp{background:#FDFDFF}.block-container{padding:18px 22px!important;max-width:100%!important}
[data-testid="stHeader"]{background:transparent;height:0}[data-testid="stToolbar"],[data-testid="stDecoration"]{display:none}
.stMain [data-testid="stVerticalBlock"]{gap:14px}
@media(min-width:900px){[data-testid="stSidebar"]{width:250px!important;min-width:250px!important}[data-testid="stSidebarCollapseButton"]{display:none}[data-testid="stSidebarHeader"]{height:12px;padding:0}}
[data-testid="stSidebar"] [data-testid="stVerticalBlock"]{gap:6px}[data-testid="stSidebar"] hr{margin:10px 0}
[class*="st-key-nav"] button{justify-content:flex-start;min-height:42px}[class*="st-key-nav"] button>div{justify-content:flex-start!important;width:100%;gap:14px}
[class*="st-key-nav"] button[kind="primary"]{background:#F0EEFC;border-color:#F0EEFC}[class*="st-key-nav"] button[kind="primary"] *{color:#4B2FE0!important}
.logo{display:flex;gap:12px;align-items:center;font:700 20px Inter;margin:4px 6px 18px}.logo img{width:30px}
.st-key-card_plan{margin-top:max(12px,calc(100vh - 720px));background:#F6F4FE}
h1{font-size:34px!important;padding:6px 0 0!important}
[class*="st-key-card"]{background:#fff;border:1px solid #EAE8F4!important;border-radius:10px;box-shadow:0 1px 4px rgba(40,30,100,.05);padding:14px 16px;transition:transform .2s,box-shadow .2s}
[class*="st-key-card"]:hover{box-shadow:0 10px 24px rgba(60,40,150,.10)}
.st-key-card_acq,.st-key-card_fun{min-height:290px}
.title{display:flex;gap:12px;align-items:center;font:700 18px Inter;white-space:nowrap}.ic{width:22px;height:22px}
[class*="st-key-link"]{display:flex;justify-content:flex-end}[class*="st-key-link"] button{color:#5B3DF5;min-height:28px}
.kpis{display:grid;grid-template-columns:repeat(auto-fit,minmax(250px,1fr));gap:18px}
.kpi{display:flex;justify-content:space-between;align-items:flex-end;height:138px;background:#fff;border:1px solid #EAE8F4;border-radius:10px;padding:12px 14px;box-shadow:0 1px 4px rgba(40,30,100,.05);transition:transform .12s,box-shadow .2s}
.kpi:hover{box-shadow:0 14px 28px rgba(60,40,150,.14)}.kpi p{display:flex;align-items:center;gap:12px;margin:0;font:600 15px Inter;white-space:nowrap}
.kpi i,.strip i{display:grid;place-items:center;width:40px;height:40px;border-radius:9px;background:#F0EEFC;flex:none}
.kpi b{display:block;font-size:32px;line-height:1.4}.kpi small{font-size:12.5px;color:#667085;white-space:nowrap}
.up{color:#079455;font-weight:600}.down{color:#D92D20;font-weight:600}.spark{width:105px;min-width:0}
.funnel{display:flex;gap:20px;align-items:center}.cone{width:60%;min-width:0;animation:fade 1s}
.funnel section{flex:1}.funnel section div{display:flex;justify-content:space-between;border-bottom:1px solid #F0EEF8;padding:6px 0;font-size:13.5px}.funnel b{text-align:right;line-height:1.2}.funnel small{display:block;color:#667085;font-weight:400;font-size:11px}
.strip{display:grid;grid-template-columns:1.25fr 1fr 1fr 1fr;background:#fff;border:1px solid #EAE8F4;border-radius:10px;padding:16px;min-height:82px}
.strip>div{display:flex;gap:14px;align-items:center;padding:0 14px}.strip>div+div{border-left:1px solid #EAE8F4}
.strip h4,.strip h5,.strip p{margin:0;padding:0}.strip h4{font-size:17px}.strip h5{font-size:13px}.strip p{font-size:12px;color:#667085}
.tbl{overflow-x:auto}.tbl table{width:100%;border-collapse:collapse;font-size:13.5px}
.tbl th,.tbl td{text-align:left;padding:5px 14px;border:0;border-bottom:1px solid #F0EEF8}.tbl th{background:#F9F8FE;font-weight:500}.tbl tr:hover td{background:#F5F3FF}
.tbl i{display:inline-block;width:26px;border-radius:50%;background:#ECE9FD;text-align:center;font:600 11px/26px Inter;margin-right:12px}
.tbl em{font-style:normal;padding:2px 10px;border-radius:20px;font-size:12px}.g{background:#D9F7E8;color:#067647}.v{background:#ECE9FD;color:#4B2FE0}.n{background:#EEF2F8}.r{background:#FDE8E7;color:#B42318}
.scatterlayer .trace{animation:fade 1.2s}@keyframes fade{from{opacity:0}}
@media(max-width:1100px){.strip{grid-template-columns:1fr}.strip>div+div{border:0}}
@media(prefers-reduced-motion:reduce){*{animation:none!important;transition:none!important}}
"""
CSS += """
.block-container{padding-top:12px!important}.logo{font-size:18px;gap:8px;white-space:nowrap;margin:4px 0 18px}.logo img{width:26px}
h1{font-size:32px!important;line-height:1.1!important}.kpi{height:128px}.st-key-card_acq,.st-key-card_fun{min-height:278px}
.stMain [data-testid="stVerticalBlock"]{gap:11px}.strip{padding:10px 16px;min-height:74px}
.st-key-link_fun button,.st-key-link_all button{margin-left:auto}.st-key-link_fun,.st-key-link_all{width:100%!important}.st-key-link_fun button p,.st-key-link_all button p{color:#5B3DF5;font-weight:600}
.st-key-seg{align-items:flex-end}.st-key-seg button{border:0!important;border-radius:8px!important;min-height:28px}
.funnel section span::first-letter{color:#5B3DF5}
.st-key-card_recent{padding:10px 16px}.tbl th,.tbl td{padding:3px 14px}
"""
CSS += ".kpis{margin-top:6px}"

CSS += """
.stApp{background:#F7F8FB}.block-container{padding:22px 32px 40px!important;max-width:1560px!important}
.stMain [data-testid="stVerticalBlock"]{gap:20px}
.stMain [data-testid="stHorizontalBlock"]{gap:20px}
[data-testid="stHeaderActionElements"]{display:none}
h1{font-size:28px!important;margin-top:8px!important}
.stMain [data-testid="stCaptionContainer"]{margin-top:-10px;font-size:15px}
[data-testid="stPopover"] button{padding:4px 10px;white-space:nowrap;background:#fff}
.kpis{gap:20px;margin:0;grid-template-columns:repeat(4,minmax(0,1fr))}
.kpi{height:auto;padding:20px;align-items:center;border-color:#E6E8EF}
.kpi p{font-size:14px;color:#475067;gap:10px}.kpi i{width:34px;height:34px}.kpi .ic{width:18px;height:18px}
.kpi b{font-size:30px;margin:12px 0 4px}.kpi small{display:block;font-size:12px}
.spark{width:64px;align-self:flex-end}
[class*="st-key-card"]{padding:22px 24px;border-color:#E6E8EF!important}
.st-key-card_acq,.st-key-card_fun{min-height:360px}.st-key-card_plan{padding:14px}
.title{font-size:17px}
.funnel{margin-top:20px;gap:24px}.cone{width:48%}.funnel section div{padding:11px 0;font-size:14px}
.strip{grid-template-columns:repeat(3,minmax(0,1fr));padding:22px 24px;row-gap:18px;border-color:#E6E8EF}
.strip>div{padding:0 20px;align-items:flex-start}
.strip>div:first-child{grid-column:1/-1;padding:0;align-items:center}
.strip>div:nth-child(2){border:0;padding-left:0}
.strip h4{font-size:17px}.strip h5{font-size:14px;line-height:1.4;margin-bottom:4px}.strip p{font-size:13px;line-height:1.5}
.st-key-card_recent{padding:22px 24px}.tbl{border:0}.tbl table{font-size:14px}
.tbl th{color:#667085;font-size:13px}.tbl th,.tbl td{padding:12px 14px}
@media(max-width:1200px){.kpis{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media(max-width:900px){.kpis,.strip{grid-template-columns:1fr}.strip>div{border:0;padding:0}}
"""
CSS += """
[data-testid="stPopover"] button{padding:4px 6px!important;min-width:64px}[data-testid="stPopover"] button *{overflow:visible!important;text-overflow:clip!important}
[data-testid="stPopover"] button>div{gap:2px}
.stMain [data-testid="stCaptionContainer"]{margin-top:-4px}
"""
