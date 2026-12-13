import html, os
import pandas as pd, plotly.express as px, plotly.graph_objects as go, streamlit as st
from dotenv import load_dotenv
from src import agents, dash, db, metrics, ml, ui

load_dotenv()
try:
    for k in ("GROQ_API_KEY", "GROQ_MODEL"):
        if k in st.secrets:
            os.environ[k] = st.secrets[k]
except FileNotFoundError:
    pass
st.set_page_config("MarketMind AI", layout="wide", initial_sidebar_state="expanded")
ui.styles()
st.html(f"<style>{dash.CSS}</style>")
db.init()
PAGES = ["Overview", "Leads", "Lead Intelligence", "Campaigns", "Content Planner", "Follow-ups", "Analytics", "AI Assistant", "Settings"]
STATES = ["Draft", "Active", "Paused", "Completed"]
RANGES = {7: "7D", 30: "30D", 90: "90D", 365: "1Y"}
ss = st.session_state
ss.setdefault("days", 30)

def go_to(page):
    ss.page = page

def pick_range():
    ss.days = ss.seg or ss.days

@st.cache_data(show_spinner="Loading data")
def load(stamp):
    return ml.score(db.leads())

leads = load(db.DB.stat().st_mtime_ns)
camps = db.query("SELECT * FROM campaigns ORDER BY started DESC")
opened = leads[~leads.status.isin(["Won", "Lost"])]
idle = opened[pd.to_datetime(opened.last_activity, format="ISO8601") < pd.Timestamp.today() - pd.Timedelta(days=int(db.setting("idle", "7")))]
urgent = idle[idle.priority == "High"]
user, role = db.setting("name", "Hamna Munir"), db.setting("role", "Administrator")
initials = "".join(w[0] for w in user.split()[:2]).upper()

logo = dash.img("<path d='M4 20v-7M12 20V4M20 20V9'/>", attrs="fill='none' stroke='#5B3DF5' stroke-width='4.5' stroke-linecap='round'")
st.sidebar.html(f"<div class='logo'>{logo}MarketMind AI</div>")
ss.setdefault("page", "Overview")
page = ss.page
for name, icon in zip(PAGES, "home group target campaign calendar_month send bar_chart auto_awesome settings".split()):
    st.sidebar.button(name, key=f"nav_{icon}", icon=f":material/{icon}:", type="primary" if name == page else "tertiary", on_click=go_to, args=(name,), width="stretch")
st.sidebar.divider()
with st.sidebar, ui.card("plan"):
    st.markdown(":violet[●] **Pro Plan**")
    st.caption("Demo, until Dec 31, 2026")
    st.button("Upgrade Plan", on_click=go_to, args=("Settings",), width="stretch")
st.html("""<script>if(!window.mmTilt&&!matchMedia('(prefers-reduced-motion: reduce)').matches){window.mmTilt=1;let last;
document.addEventListener('mousemove',e=>{const c=e.target.closest('[class*="st-key-card"]');if(last&&last!==c)last.style.transform='';last=c;if(!c)return;const r=c.getBoundingClientRect();
c.style.transform=`perspective(1200px) rotateX(${-(e.clientY-r.top-r.height/2)/r.height*2}deg) rotateY(${(e.clientX-r.left-r.width/2)/r.width*2}deg) translateY(-3px)`})}</script>""", unsafe_allow_javascript=True)

a, _, b, c, d = st.columns([5, 4.2, 1.6, .6, .7], vertical_alignment="center")
q = a.text_input("Search", placeholder="Search anything...   (⌘ K)", icon=":material/search:", label_visibility="collapsed")
days = b.selectbox("Date range", list(RANGES), key="days", format_func=lambda n: f"Last {n} days", label_visibility="collapsed")
with c.popover("", icon=":material/notifications_unread:" if len(urgent) else ":material/notifications:"):
    st.write(f"{len(urgent)} high-priority leads are waiting for follow-up.")
    st.button("Review follow-ups", on_click=go_to, args=("Follow-ups",))
with d.popover(initials or "Me"):
    st.write(f"{user}, {role}")
    st.button("Open settings", on_click=go_to, args=("Settings",))

cur, prev = metrics.window(leads, "created", days), metrics.window(leads, "created", days, 1)
ccur, cprev = metrics.window(camps, "started", days), metrics.window(camps, "started", days, 1)
now, before = metrics.kpis(cur, ccur), metrics.kpis(prev, cprev)
notes = metrics.insights(cur, prev, ccur)
report = f"# MarketMind AI report, last {days} days\n\n" + "\n".join(f"- {k}: {'n/a' if v is None else round(v, 1)}" for k, v in now.items()) + "\n\n" + "\n".join(f"- {k}: {v}" for k, v in notes)

st.title("Business Overview" if page == "Overview" else page)
if page == "Overview":
    st.caption("Your business performance at a glance.")
if q:
    st.subheader("Search results")
    ui.table(leads[(leads["name"] + " " + leads.company).str.contains(q, case=False, regex=False)][["name", "company", "status"]].head(100))
    ui.table(camps[(camps["name"] + " " + camps.audience).str.contains(q, case=False, regex=False)][["name", "channel", "status"]])

def kpi_row():
    dash.kpis(now, before, dash.series(leads, camps, days), days)

def acquisition():
    fig = go.Figure()
    step = max(days // 6, 1)
    for data, back, label, dashed in [(prev, 1, "Last period", "dash"), (cur, 0, "Leads", "solid")]:
        age = (pd.Timestamp.today().normalize() - pd.to_datetime(data.created)).dt.days - days * back
        counts = [int(((age >= i * step) & (age < (i + 1) * step if i < 5 else age < days)).sum()) for i in range(5, -1, -1)]
        x = [pd.Timestamp.today().normalize() - pd.Timedelta(days=i * step) for i in range(5, -1, -1)]
        fig.add_scatter(x=x, y=counts, name=label, mode="lines+markers", fill="tozeroy", fillcolor="rgba(91,61,245,.05)", line=dict(shape="spline", smoothing=.8, dash=dashed, color="#5B3DF5" if back == 0 else "#C4BAFA"))
    fig.update_layout(height=205, margin=dict(l=0, r=8, t=18, b=0), xaxis=dict(tickformat="%b %d"), yaxis=dict(tickformat="~s", rangemode="tozero"), template="plotly_white", hovermode="x unified", legend=dict(orientation="h", x=1, xanchor="right", y=1.15))
    last = fig.data[-1]
    before_last = fig.data[0].y[-1]
    change = f"  <span style='color:#079455'>{(last.y[-1] - before_last) / before_last:+.1%}</span>" if before_last else ""
    fig.add_annotation(x=last.x[-1], y=last.y[-1], text=f"<b>{last.y[-1]:,}</b>{change}", showarrow=False, xanchor="right", yshift=18, bgcolor="white", bordercolor="#EAE8F4", borderpad=5)
    st.plotly_chart(fig, width="stretch", key="acq", config={"displayModeBar": False})

def analytics():
    a, b = st.columns([3, 2])
    with a:
        trend = cur.assign(week=pd.to_datetime(cur.created).dt.to_period("W").dt.start_time).groupby("week", as_index=False).size()
        ui.chart(px.line(trend, x="week", y="size", markers=True, labels={"size": "New leads", "week": "Week"}), "trend", "Lead acquisition")
    with b:
        stages = [len(cur), int((cur.status != "New").sum()), now["Qualified leads"], int((cur.status == "Won").sum())]
        ui.chart(go.Figure(go.Funnel(y=["Captured", "Contacted", "Qualified", "Won"], x=stages, marker_color="#5B4BC4")), "funnel", "Conversion funnel (current status)")
    a, b = st.columns([3, 2])
    with a:
        ui.chart(px.bar(ccur, x="name", y=["spend", "revenue"], barmode="group", labels={"name": "", "value": "USD", "variable": ""}), "camp", "Campaign spend and revenue")
    with b:
        ui.chart(px.pie(cur, names="source", hole=.62), "source", "Lead sources")

def lead_table(data):
    a, b, c = st.columns(3)
    text = a.text_input("Find a lead")
    src = b.multiselect("Source", db.SOURCES)
    stat = c.multiselect("Status", db.STATUSES)
    v = data[(data["name"] + " " + data.company).str.contains(text, case=False, regex=False)] if len(data) else data
    v = v[v.source.isin(src or db.SOURCES) & v.status.isin(stat or db.STATUSES)].sort_values("last_activity", ascending=False).head(500)
    v = v.assign(score=(v.probability * 100).round())
    ui.table(v[["name", "company", "source", "score", "status", "last_activity"]], column_config={"score": st.column_config.ProgressColumn("Lead score", min_value=0, max_value=100, format="%d")})

def campaign_table():
    v = camps.assign(performance=[f"{(r - s) / s:.0%} ROI" if s else "No spend yet" for s, r in zip(camps.spend, camps.revenue)])
    ui.table(v[["name", "channel", "audience", "status", "performance"]])

def assistant(key):
    with st.form(key):
        question = st.text_input("Ask a business question", placeholder="Which leads should I contact first?")
        if st.form_submit_button("Ask") and question.strip():
            with st.spinner("Analyzing"):
                how, res = agents.orchestrate(question + "\nDashboard facts: " + " ".join(v for _, v in notes) if agents.has_llm() else question)
            ss[key + "_a"] = f"*Routed by {how}*\n\n" + "\n\n".join(f"**{n}**\n\n{r}" for n, r in res)
            db.save("assistant", ss[key + "_a"])
    if key + "_a" in ss:
        st.markdown(ss[key + "_a"])

def generate(kind, key, fn):
    if st.button(f"Generate {kind}", type="primary"):
        with st.spinner("Working"):
            ss[key] = fn()
        db.save(kind, ss[key])
    if key in ss:
        st.markdown(ss[key])
        st.download_button("Download draft", ss[key], f"{key}.md")

names = dict(zip(leads.id, leads["name"] + ", " + leads.company))

if page == "Overview":
    kpi_row()
    left, right = st.columns([1.04, 1])
    with left, ui.card("acq"):
        h, r = st.columns([1.3, 1], vertical_alignment="center")
        with h:
            dash.title("bars", "Lead Acquisition")
        with r:
            ss.seg = days
            st.segmented_control("Period", list(RANGES), key="seg", format_func=RANGES.get, on_change=pick_range, label_visibility="collapsed")
        acquisition()
    with right, ui.card("fun"):
        h, r = st.columns([2, 1], vertical_alignment="center")
        with h:
            dash.title("funnel", "Conversion Funnel")
        r.button("View Details →", key="link_fun", type="tertiary", on_click=go_to, args=("Analytics",))
        dash.funnel([("Total Leads", len(cur)), ("Engaged", int((cur.status != "New").sum())), ("Qualified", now["Qualified leads"]), ("Converted", int((cur.status == "Won").sum()))])
    items = []
    if now["Conversion rate"] is not None and before["Conversion rate"] is not None:
        diff = now["Conversion rate"] - before["Conversion rate"]
        items.append((f"Conversion rate is {'up' if diff >= 0 else 'down'} {abs(diff):.1f} points", "Keep investing in what works." if diff >= 0 else "Review follow-up speed on open leads."))
    if len(cur):
        share = cur.source.value_counts(normalize=True)
        items.append((f"{share.index[0]} drives {share.iloc[0]:.0%} of new leads", "Check its win rate before raising budget."))
    paid = ccur[ccur.spend > 0]
    if len(paid):
        roi = (paid.revenue - paid.spend) / paid.spend
        items.append((f"{paid.loc[roi.idxmax(), 'name']} returns {roi.max():.0%} ROI", "Use it as the model for the next campaign."))
    dash.insights(items)
    with ui.card("recent"):
        h, r = st.columns([4, 1], vertical_alignment="center")
        with h:
            dash.title("users", "Recent Leads")
        r.button("View All →", key="link_all", type="tertiary", on_click=go_to, args=("Leads",))
        dash.recent(leads.assign(t=pd.to_datetime(leads.last_activity, format="ISO8601")).nlargest(3, ["t", "probability"]))
elif page == "Leads":
    with st.expander("Add a lead"), st.form("add", clear_on_submit=True):
        a, b = st.columns(2)
        data = dict(name=a.text_input("Name"), email=b.text_input("Email"), company=a.text_input("Company"), source=b.selectbox("Source", db.SOURCES), status=a.selectbox("Status", db.STATUSES), budget=b.number_input("Budget (USD)", 0), interactions=a.number_input("Interactions", 0), email_opens=b.number_input("Email opens", 0), days_since_contact=a.number_input("Days since contact", 0), notes=b.text_input("Notes"))
        if st.form_submit_button("Add lead"):
            try:
                db.add_lead(data); st.rerun()
            except ValueError as err:
                st.error(str(err))
    lead_table(leads)
    if names:
        a, b = st.columns(2)
        pick = a.selectbox("Lead to update", list(names)[:500], format_func=names.get)
        status = b.selectbox("New status", db.STATUSES)
        if a.button("Update status"):
            db.set_status(pick, status); st.rerun()
        if b.checkbox("Confirm deletion") and b.button("Delete lead"):
            db.delete(pick); st.rerun()
elif page == "Lead Intelligence":
    ui.chart(px.histogram(leads, x="probability", color="priority", nbins=20), "dist", "Predicted conversion by priority")
    lead_table(leads)
    m = ml.model()[1]
    st.caption(f"Logistic regression trained on synthetic data. Test accuracy {m['accuracy']:.0%}, ROC AUC {m['roc_auc']:.2f}.")
elif page == "Campaigns":
    with st.form("campaign"):
        name, audience = st.text_input("Campaign name"), st.text_input("Target audience")
        product, goal = st.text_input("Product"), st.text_input("Goal")
        channel = st.selectbox("Channel", ["Email", "LinkedIn", "Social", "SEO", "Website", "Referral"])
        if st.form_submit_button("Generate and save draft"):
            if all(x.strip() for x in (name, audience, product, goal)):
                db.add_campaign(name, channel, audience)
                ss.plan = agents.strategy_agent(f"Channel: {channel}", audience=audience, product=product, goal=goal)
                db.save("campaign", ss.plan); st.rerun()
            st.error("Fill in all fields.")
    if "plan" in ss:
        st.markdown(ss.plan)
    campaign_table()
    if len(camps):
        cn = dict(zip(camps.id, camps["name"]))
        cid = st.selectbox("Update results for", list(cn), format_func=cn.get)
        row = camps[camps.id == cid].iloc[0]
        a, b, c = st.columns(3)
        status = a.selectbox("Status", STATES, STATES.index(row.status), key=f"s{cid}")
        spend = b.number_input("Spend (USD)", 0.0, value=float(row.spend), key=f"p{cid}")
        revenue = c.number_input("Revenue (USD)", 0.0, value=float(row.revenue), key=f"r{cid}")
        if st.button("Save results"):
            db.update_campaign(cid, status, spend, revenue); st.rerun()
elif page == "Content Planner":
    topic = st.text_input("Product or topic", "Lunch boxes")
    platform = st.selectbox("Platform", ["Instagram", "Facebook", "LinkedIn", "X"])
    n = st.slider("Days", 3, 30, 7)
    if topic.strip():
        generate("content calendar", "content", lambda: agents.content_agent("", topic, platform, n))
    st.subheader("Saved calendars")
    for _, r in db.query("SELECT created, content FROM outputs WHERE kind='content calendar' ORDER BY id DESC LIMIT 5").iterrows():
        with st.expander(r.created):
            st.markdown(r.content)
elif page == "Follow-ups":
    st.caption("Automation drafts messages for idle open leads. Nothing is sent automatically.")
    with st.form("rule"):
        gap = st.number_input("Follow up after idle days", 1, 90, int(db.setting("idle", "7")))
        auto = st.toggle("Draft automatically when this page opens", db.setting("auto", "0") == "1")
        if st.form_submit_button("Save rule"):
            db.set_setting("idle", str(gap)); db.set_setting("auto", str(int(auto))); st.rerun()
    done = set(db.query("SELECT kind FROM outputs WHERE kind LIKE 'auto:%' AND date(created)=date('now')").kind)
    due = [i for i in idle.sort_values("probability", ascending=False).id if f"auto:{i}" not in done][:5]
    if due and (st.button("Draft due follow-ups (up to 5)") or (db.setting("auto", "0") == "1" and not done)):
        with st.spinner("Drafting"):
            for i in due:
                db.save(f"auto:{i}", agents.followup_agent("", i))
    for _, r in db.query("SELECT kind, content FROM outputs WHERE kind LIKE 'auto:%' ORDER BY id DESC LIMIT 5").iterrows():
        with st.expander("Draft for " + names.get(int(r.kind[5:]), "deleted lead")):
            st.markdown(r.content)
    ui.table(idle[["name", "company", "priority", "status", "last_activity"]].head(200))
    if names:
        pick = st.selectbox("Lead", list(names)[:500], format_func=names.get)
        generate("follow-up", f"followup{pick}", lambda: agents.followup_agent("", pick))
        if st.button("Mark as contacted"):
            db.set_status(pick, "Contacted"); st.rerun()
elif page == "Analytics":
    kpi_row()
    analytics()
    campaign_table()
    st.download_button("Export report", report, "marketmind_report.md")
    st.download_button("Download lead data (CSV)", leads.to_csv(index=False), "leads.csv")
elif page == "AI Assistant":
    assistant("workspace")
    st.subheader("Saved outputs")
    for _, r in db.history().iterrows():
        with st.expander(f"{r.kind}, {r.created}"):
            st.markdown(r.content)
else:
    with st.form("settings"):
        new_name, new_role = st.text_input("Name", user), st.text_input("Role", role)
        if st.form_submit_button("Save settings") and new_name.strip():
            db.set_setting("name", new_name.strip()); db.set_setting("role", new_role.strip()); st.rerun()
    st.write("Groq connection: " + ("configured" if agents.has_llm() else "demo mode. Add GROQ_API_KEY to .env and restart."))
