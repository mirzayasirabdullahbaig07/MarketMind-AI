"""Lead scoring. Trained on SYNTHETIC data: replace with real won/lost history before business use."""
from functools import lru_cache
import joblib, numpy as np, pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, roc_auc_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from .db import ROOT, SOURCES

NUM = ["budget", "interactions", "email_opens", "days_since_contact"]

def synthetic(n=3000, seed=42):
    r = np.random.default_rng(seed)
    X = pd.DataFrame({"source": r.choice(SOURCES, n), "budget": r.lognormal(8, .8, n),
        "interactions": r.poisson(4, n), "email_opens": r.poisson(3, n), "days_since_contact": r.integers(0, 60, n)})
    effect = X.source.map(dict(zip(SOURCES, [1, .3, .2, 0, -.3, -1])))
    z = -1.4 + effect + .00008 * X.budget + .3 * X.interactions + .2 * X.email_opens - .05 * X.days_since_contact
    return X, r.binomial(1, 1 / (1 + np.exp(-z)))

@lru_cache(maxsize=1)
def model():
    X, y = synthetic()
    a, b, c, d = train_test_split(X, y, test_size=.25, random_state=42, stratify=y)
    pipe = Pipeline([("prep", ColumnTransformer([("num", StandardScaler(), NUM), ("cat", OneHotEncoder(handle_unknown="ignore"), ["source"])])),
                     ("clf", LogisticRegression(max_iter=1000))]).fit(a, c)
    p = pipe.predict_proba(b)[:, 1]
    metrics = {"accuracy": accuracy_score(d, p >= .5), "roc_auc": roc_auc_score(d, p)}
    joblib.dump(pipe, ROOT / "models" / "lead_model.joblib")
    return pipe, metrics

def score(df):
    if df.empty:
        return df.assign(probability=[], priority=[])
    p = model()[0].predict_proba(df[NUM + ["source"]])[:, 1]
    return df.assign(probability=p.round(3), priority=np.select([p >= .7, p >= .4], ["High", "Medium"], "Low")).sort_values("probability", ascending=False)
