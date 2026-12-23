"""Run the whole analysis with one command: python run_analysis.py

Reads the clean orders file made by the brief 1 pipeline, builds shopping
attempts, runs every check, writes reports/results.json and the charts.
"""
import argparse
import json
import time
from pathlib import Path

from analysis import charts, config, findings
from analysis.attempts import add_attempts
from analysis.load import build_orders, load_lines


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--data", type=Path, default=config.DATA_FILE,
                   help="path to pakistan_ecommerce_clean.csv from the brief 1 pipeline")
    args = p.parse_args()
    if not args.data.exists():
        raise SystemExit(f"Clean data not found at {args.data}.\n"
                         "Run the brief 1 pipeline (github.com/saba-17/brief1-cleaning-pipeline) and copy "
                         "data/processed/pakistan_ecommerce_clean.csv here, or pass --data <path>.")
    t0 = time.time()
    lines = load_lines(args.data)
    orders = build_orders(lines)
    print(f"[load] {len(lines):,} order lines -> {len(orders):,} orders with a final outcome")

    orders, attempts, links = add_attempts(lines, orders)
    print(f"[attempts] {len(attempts):,} shopping attempts")

    rates = findings.cancel_rates_by_payment(orders, attempts)
    after = findings.after_cancel(orders)
    value = findings.value_double_count(orders, attempts)
    switch = findings.switch_to_cod(orders, attempts)
    follow = findings.placebo_follow_up(orders, links)
    windows = findings.window_check(lines, orders)
    heavy = findings.heavy_account_check(orders, attempts)
    years = findings.year_check(orders, attempts)
    trend_q = findings.trend_by_quarter(orders)
    trend_y = findings.trend_by_year(orders)
    disc, disc_online_share = findings.discount_check(orders)

    results = {
        "orders": len(orders), "attempts": len(attempts),
        "rates_by_payment": (rates.round(4)).to_dict(orient="index"),
        "after_cancel": after.round(4).to_dict(orient="index"),
        "value": value, "switch_to_cod": switch,
        "followed_within_1_day_by_outcome": (100 * follow).round(1).to_dict(),
        "window_check": windows.to_dict(orient="records"),
        "heavy_account_check": heavy,
        "year_check": years.to_dict(orient="index"),
        "trend_by_year": trend_y.to_dict(orient="records"),
        "discount_cancel_rate": {f"{g}|{'discount' if d else 'no_discount'}": round(100 * v, 1)
                                 for (g, d), v in disc["mean"].stack().dropna().items()},
        "discount_online_share": {("discount" if k else "no_discount"): round(100 * v, 1)
                                  for k, v in disc_online_share.items()},
    }
    config.RESULTS_FILE.parent.mkdir(parents=True, exist_ok=True)
    config.RESULTS_FILE.write_text(json.dumps(results, indent=2, default=str))
    print(f"[save] {config.RESULTS_FILE.relative_to(config.ROOT)}")

    n_by_outcome = orders["outcome"].value_counts().to_dict()
    for path in [charts.fig_orders_vs_attempts(rates), charts.fig_after_cancel(after),
                 charts.fig_placebo(follow, n_by_outcome), charts.fig_trend(trend_q),
                 charts.fig_discount(disc, disc_online_share)]:
        print(f"[chart] {path.relative_to(config.ROOT)}")
    print(f"[done] finished in {time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
