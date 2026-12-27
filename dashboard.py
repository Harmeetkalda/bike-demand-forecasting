"""Embed aggregate results only. No CDN, external scripts or raw transactions."""
import json
from pathlib import Path


def render(results, path):
    groups = {"All 112 days": results}
    for start, block in results.groupby("window"):
        groups[f"Days {start}–{start+27}"] = block
    summary = {}
    for name, rows in groups.items():
        errors = rows[["model", "baseline"]].sub(rows.bikers, axis=0).abs()
        daily = errors.groupby(rows.day).mean()
        summary[name] = dict(
            count=len(rows), days=len(daily),
            wins=int((daily.model < daily.baseline).sum()),
            mae=errors.mean().to_dict(),
            hourly=rows.groupby("hr")[["bikers", "model", "baseline"]].mean().round(2).values.tolist())
    template = Path(__file__).with_name("template.html").read_text(encoding="utf8")
    path.write_text(template.replace("__RESULTS__", json.dumps(summary)), encoding="utf8")
