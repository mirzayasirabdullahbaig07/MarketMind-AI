"""Deterministic demo data: the last 60 days reproduce the reference dashboard figures."""
from datetime import date, datetime, time, timedelta
import numpy as np, pandas as pd
from . import db, ml

def block(r, first, sizes, won, qual):
    """Leads for consecutive 5-day buckets, oldest first."""
    n = sum(sizes)
    age = np.concatenate([first - 5 * i - r.integers(0, 5, s) for i, s in enumerate(sizes)])
    new = int(n * 3520 / 12480)
    status = np.repeat(["Won", "Qualified", "New", "Contacted", "Lost"], [won, qual, new, int((n - won - qual - new) * .8), 0])
    status = np.concatenate([status, np.repeat("Lost", n - len(status))])
    linked = round(n * .42)
    source = np.concatenate([np.repeat("LinkedIn", linked), r.choice([s for s in db.SOURCES if s != "LinkedIn"], n - linked)])
    created = [str(date.today() - timedelta(int(a))) for a in age]
    return pd.DataFrame({"company": "Demo Co", "source": r.permutation(source), "status": r.permutation(status),
        "budget": r.integers(500, 9000, n), "interactions": r.poisson(3, n), "email_opens": r.poisson(2, n),
        "days_since_contact": r.integers(5, 50, n), "notes": "Fictional sample", "created": created, "last_activity": created})

def leads():
    r = np.random.default_rng(7)
    parts = [block(r, 29, [1500, 1850, 2000, 2100, 2350, 2680], 2181, 2139),
             block(r, 59, [1450, 1700, 1750, 1900, 2100, 2193], 1709, 1930)]
    for m in range(2, 12):  # older history for the 90D and 1Y views
        n = 9500 - m * 400
        parts.append(block(r, m * 30 + 29, [n // 6] * 6, int(n * .15), int(n * .17)))
    df = pd.concat(parts, ignore_index=True)
    first = ["Ali", "Sara", "Omar", "Lina", "John", "Mei", "Zara", "Lucas"]
    last = ["Ahmed", "Smith", "Chen", "Garcia", "Malik", "Brown"]
    df["name"] = [f"{first[i % 8]} {last[i % 6]}" for i in range(len(df))]
    df["email"] = [f"lead{i}@example.com" for i in range(len(df))]
    # Three featured leads. Budget is solved so the real model returns the target score.
    pipe = ml.model()[0]
    for i, (name, co, src, status, target, hm) in enumerate([
            ("Ayesha Khan", "TechNova Solutions", "LinkedIn", "Qualified", .98, time(14, 14)),
            ("Daniel Kim", "GrowthLabs", "Website", "Contacted", .94, time(13, 47)),
            ("Maria Gonzalez", "Summit Digital", "Referral", "New", .91, time(13, 32))]):
        row = df.index[(df.status == status) & (df.source == src) & (df.created >= str(date.today() - timedelta(29)))][0]
        df.loc[row, ["name", "company", "interactions", "email_opens", "days_since_contact"]] = [name, co, 7 if target > .93 else 5, 5 if target > .93 else 3, 0]
        lo, hi = 0, 90000
        for _ in range(30):
            df.loc[row, "budget"] = int((lo + hi) / 2)
            p = pipe.predict_proba(df.loc[[row], ml.NUM + ["source"]])[0, 1]
            lo, hi = ((lo + hi) / 2, hi) if p < target else (lo, (lo + hi) / 2)
        df.loc[row, "last_activity"] = f"{datetime.combine(date.today(), hm):%Y-%m-%d %H:%M}"
    return df[db.COLS]

CAMPAIGNS = [("Email nurture", "Email", "Warm leads", "Active", 8, 3000, 19000), ("Founder outreach", "LinkedIn", "Founders", "Active", 14, 4000, 20200),
    ("Search content", "SEO", "Local buyers", "Completed", 22, 3000, 12000), ("Seasonal offer", "Social", "Past customers", "Completed", 40, 4000, 19000),
    ("Referral rewards", "Referral", "Customers", "Completed", 48, 3000, 16670), ("Product webinar", "Website", "New visitors", "Completed", 55, 3000, 14000)]
