from datetime import date, timedelta
import pandas as pd

def window(df, col, days, back=0):
    end = pd.Timestamp(date.today() - timedelta(days * back))
    d = pd.to_datetime(df[col])
    return df[(d > end - pd.Timedelta(days=days)) & (d <= end)]

def kpis(leads, camps):
    q = int(leads.status.isin(["Qualified", "Won"]).sum())
    spend = camps.spend.sum()
    return {"Total leads": len(leads), "Qualified leads": q,
            "Conversion rate": (leads.status == "Won").mean() * 100 if len(leads) else None,
            "Campaign ROI": (camps.revenue.sum() - spend) / spend * 100 if spend else None}

def insights(cur, prev, camps):
    out = []
    if len(cur) and len(prev):
        a, b = cur.probability.mean(), prev.probability.mean()
        out.append(("Lead quality", f"Average predicted conversion is {a:.0%}, against {b:.0%} in the previous period."))
    hot = cur[(cur.priority == "High") & ~cur.status.isin(["Won", "Lost"])]
    out.append(("Opportunity", f"{len(hot)} open high-priority leads carry ${hot.budget.sum():,.0f} in stated budget."))
    c = camps[camps.spend > 0]
    if len(c):
        roi = (c.revenue - c.spend) / c.spend
        out.append(("Campaigns", f"{c.loc[roi.idxmax(), 'name']} has the highest ROI ({roi.max():.0%}); {c.loc[roi.idxmin(), 'name']} the lowest ({roi.min():.0%})."))
    out.append(("Recommended action", "Contact the open high-priority leads first." if len(hot) else "Add or re-engage leads to rebuild the pipeline."))
    return out
