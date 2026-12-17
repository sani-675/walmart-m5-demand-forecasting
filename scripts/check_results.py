"""Check the published M5 results without the raw sales files or ML packages."""
import csv
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "results"


def rows(name):
    with (ROOT / name).open(encoding="utf-8-sig", newline="") as source:
        yield from csv.DictReader(source)


def check(condition, message):
    if not condition:
        raise ValueError(message)


def main():
    scores = {r["model"]: r for r in rows("metrics/holdout.csv")}
    tuned = scores["LightGBM tuned"]
    baseline = scores["Seasonal naive"]
    improvement = 100 * (1 - float(tuned["WRMSSE"]) / float(baseline["WRMSSE"]))
    check(round(improvement, 1) == 22.3, "Unexpected reduction in weighted error")
    for row, mae, wrmsse in [(tuned, 1.04, 0.676), (baseline, 1.24, 0.870)]:
        check(round(float(row["MAE"]), 2) == mae, "MAE changed")
        check(round(float(row["WRMSSE"]), 3) == wrmsse, "WRMSSE changed")
    splits = list(rows("metrics/splits.csv"))
    check(len(splits) == 4 and all(int(s["scored_rows"]) == 30490 * 28 for s in splits),
          "Unexpected evaluation windows")
    check(int(splits[-1]["fit_rows"]) == 66 * 30490 * 2, "Final fit size changed")
    forecast = [float(r["predicted_units"]) for r in rows("predictions/forecast_total.csv")]
    weeks = [sum(forecast[i:i + 7]) for i in range(0, len(forecast), 7)]
    check(len(forecast) == 28 and round(sum(forecast)) == 1237284, "Forecast changed")
    check(weeks.index(max(weeks)) == 2, "Peak week changed")
    scenarios = {}
    for row in rows("inventory/sensitivity_and_policy_metrics.csv"):
        parts = sum(Decimal(row[k]) for k in ("holding_cost", "ordering_cost", "lost_sales_cost"))
        check(abs(parts - Decimal(row["total_cost"])) < Decimal("0.01"), "Cost mismatch")
        scenarios.setdefault(row["scenario"], {})[row["policy"]] = row
    check(len(scenarios) == 11, "Missing scenarios")
    for name, cases in scenarios.items():
        check(len(cases) == 3, f"Missing policy for {name}")
        winner = min(cases, key=lambda k: float(cases[k]["total_cost"]))
        check(winner == "Traditional EOQ", f"Unexpected winner for {name}")
    base = scenarios["base"]
    for policy, cost, fill in (("Traditional EOQ", 1083683, 94.23),
                               ("Traditional dynamic", 1672830, 93.54),
                               ("ML dynamic", 1682823, 93.49)):
        check(round(float(base[policy]["total_cost"])) == cost, f"Cost changed for {policy}")
        check(round(float(base[policy]["fill_rate"]) * 100, 2) == fill, f"Fill rate changed for {policy}")
    orders = [int(float(r["recommended_order"])) for r in rows("inventory/replenishment_recommendations.csv")]
    check(len(orders) == 30490 and sum(orders) == 223878, "Initial orders changed")
    print(f"Verified {improvement:.1f}% lower weighted error and {sum(forecast):,.0f} forecast units.")
    print(f"Verified {len(scenarios)} inventory scenarios and {sum(orders):,} units to order.")


if __name__ == "__main__":
    main()
