"""Reproducible analysis of a *simulated* returns process; standard library only."""
from pathlib import Path
import csv, json, math, statistics
ROOT = Path(__file__).resolve().parents[1]
STAGES = ("intake", "verify", "decision", "refund")
COST_PER_HOUR_RUB = 900  # Assumed blended labor cost; not measured.
ROUTES = ("standard", "exception")
NUMERIC_FIELDS = tuple(
    field
    for mode in ("as_is", "to_be")
    for field in (*(f"{mode}_{stage}_h" for stage in STAGES), f"{mode}_handle_min")
)

def load_cases(path=ROOT / "data" / "returns_cases_synthetic.csv"):
    with Path(path).open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    for line, row in enumerate(rows, start=2):
        for field in NUMERIC_FIELDS:
            try:
                row[field] = float(row[field])
            except (KeyError, TypeError, ValueError):
                raise ValueError(f"CSV line {line}: invalid {field}") from None
    return rows

def total_hours(row, mode):
    return sum(row[f"{mode}_{stage}_h"] for stage in STAGES)

def _validate_cases(rows):
    if not rows:
        raise ValueError("No cases")
    seen_ids = set()
    for row in rows:
        case_id = row.get("case_id")
        if not case_id or case_id in seen_ids:
            raise ValueError(f"Missing or duplicate case ID: {case_id!r}")
        seen_ids.add(case_id)
        if row.get("route") not in ROUTES:
            raise ValueError(f"{case_id}: unknown route")
        for field in NUMERIC_FIELDS:
            value = row.get(field)
            if not isinstance(value, (int, float)) or not math.isfinite(value) or value < 0:
                raise ValueError(f"{case_id}: {field} must be finite and nonnegative")


def _timing_metrics(hours):
    if not hours:
        return dict.fromkeys(("mean_h", "p90_h", "sla_48h_pct"))
    hours = sorted(hours)
    rank = (9 * len(hours) + 9) // 10  # Nearest rank, ceil(0.90 * n).
    return {
        "mean_h": round(statistics.mean(hours), 2),
        "p90_h": round(hours[rank - 1], 2),
        "sla_48h_pct": round(100 * sum(hour <= 48 for hour in hours) / len(hours), 2),
    }


def _metrics(segment):
    baseline = [total_hours(row, "as_is") for row in segment]
    target = [total_hours(row, "to_be") for row in segment]
    saved = math.fsum(row["as_is_handle_min"] - row["to_be_handle_min"] for row in segment) / 60
    return {
        "cases": len(segment),
        "as_is": _timing_metrics(baseline),
        "to_be": _timing_metrics(target),
        "handling_hours_saved": round(saved, 2),
        "labor_savings_rub": round(saved * COST_PER_HOUR_RUB, 2),
    }


def summarize(rows):
    _validate_cases(rows)
    all_stats = _metrics(rows)
    base_total = math.fsum(total_hours(row, "as_is") for row in rows)
    to_be_total = math.fsum(total_hours(row, "to_be") for row in rows)
    all_stats["mean_cycle_time_reduction_pct"] = (
        round(100 * (1 - to_be_total / base_total), 2) if base_total else None
    )
    return {
        "all": all_stats,
        **{route: _metrics([row for row in rows if row["route"] == route]) for route in ROUTES},
        "assumptions": {
            "labor_cost_rub_per_hour": COST_PER_HOUR_RUB,
            "sla_hours": 48,
            "scenario": "Simulated TO-BE, not observed after rollout",
        },
    }


def main():
    result=summarize(load_cases())
    out=ROOT/"reports"/"summary.json"
    out.parent.mkdir(parents=True,exist_ok=True)
    out.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(result["all"],ensure_ascii=False,indent=2))

if __name__=="__main__":
    main()
