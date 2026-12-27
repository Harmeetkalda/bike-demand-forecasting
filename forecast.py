"""Day-ahead hourly demand, with one model refit per backtest window."""
from pathlib import Path
import os
os.environ.setdefault("OMP_NUM_THREADS", "2")
import importlib.metadata as metadata
import sqlite3
import pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor

ROOT = Path(__file__).resolve().parent
FEATURES = ["hr", "weekday", "workingday", "holiday", "yesterday",
            "last_week", "recent_mean", "weekday_mean", "work_pattern"]


def data():
    source = metadata.distribution("ISLP").locate_file("ISLP/data/Bikeshare.csv")
    rows = pd.read_csv(source, usecols=["day", "hr", "weekday", "holiday",
                                        "workingday", "bikers"])
    if rows.duplicated(["day", "hr"]).any() or rows.isna().any().any():
        raise ValueError("Expected unique, complete observations by day and hour")
    return rows


def features(rows):
    db = sqlite3.connect(":memory:")
    try:
        rows.to_sql("rides", db, index=False)
        db.execute("CREATE INDEX history ON rides(hr, day)")
        return pd.read_sql_query((ROOT / "features.sql").read_text(), db)
    finally:
        db.close()


def backtest(frame):
    for start in (254, 282, 310, 338):
        train = frame[frame.day < start]
        test = frame[frame.day.between(start, start + 27)].copy()
        model = HistGradientBoostingRegressor(
            max_iter=120, learning_rate=0.06, max_leaf_nodes=15,
            early_stopping=False, random_state=42)
        model.fit(train[FEATURES], train.bikers)
        test["model"] = model.predict(test[FEATURES]).clip(min=0)
        test["baseline"] = test.last_week.fillna(test.recent_mean).fillna(test.weekday_mean)
        if test.baseline.isna().any():
            raise ValueError("No baseline available")
        yield test[["day", "hr", "bikers", "baseline", "model"]].assign(window=start)


def score(frame):
    return pd.Series({key: (frame[key]-frame.bikers).abs().mean()
                      for key in ["baseline", "model"]})


def run():
    from dashboard import render
    rides = data()
    results = pd.concat(backtest(features(rides)), ignore_index=True)
    table = results.groupby("window")[["baseline","model","bikers"]].apply(score)
    table.loc["Overall"] = score(results)
    table["improvement_pct"] = 100 * (1 - table.model / table.baseline)
    print(table.round(2))
    print(len(results), "observed hours")
    print(results.groupby("day").size().value_counts())
    render(results, ROOT / "index.html")


if __name__ == "__main__":
    run()
