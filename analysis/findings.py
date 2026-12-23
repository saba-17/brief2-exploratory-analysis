"""Every number in the README comes from a function in this file."""
import numpy as np
import pandas as pd

from . import config
from .attempts import add_attempts


def pct(x):
    return round(100 * float(x), 1)


# ---------------------------------------------------------------- main finding
def cancel_rates_by_payment(orders, attempts):
    """Cancelled share of orders vs. share of attempts where nothing was bought."""
    by_order = orders.groupby("payment").agg(orders=("order_id", "size"),
                                             order_cancel_rate=("cancelled", "mean"))
    by_attempt = attempts.groupby("first_payment").agg(
        attempts=("n_orders", "size"),
        attempt_nothing_bought=("all_cancelled", "mean"),
        attempt_bought=("bought", "mean"),
        orders_per_attempt=("n_orders", "mean"))
    table = by_order.join(by_attempt)
    total = pd.DataFrame({
        "orders": [len(orders)], "order_cancel_rate": [orders["cancelled"].mean()],
        "attempts": [len(attempts)], "attempt_nothing_bought": [attempts["all_cancelled"].mean()],
        "attempt_bought": [attempts["bought"].mean()],
        "orders_per_attempt": [attempts["n_orders"].mean()]}, index=["all"])
    return pd.concat([table, total])


def after_cancel(orders):
    """For every cancelled order: was it retried, and did the retry end in a purchase?"""
    c = orders[orders["cancelled"]].copy()
    c["what_happened"] = np.select(
        [c["in_retry_chain"] & c["attempt_bought"], c["in_retry_chain"]],
        ["retried and bought", "retried, never bought"], "not retried")
    t = pd.crosstab(c["payment"], c["what_happened"], normalize="index")
    t.loc["all"] = c["what_happened"].value_counts(normalize=True)
    t["cancelled_orders"] = c["payment"].value_counts()
    t.loc["all", "cancelled_orders"] = len(c)
    return t


def value_double_count(orders, attempts):
    """How much of the 'cancelled order value' is the same basket counted again.

    Lost value is counted once per attempt that ended with nothing bought
    (value of its first order). Everything else in the cancelled total is either
    a repeat of that basket or a basket that was bought in the end.
    Also done with order values capped at the 99.9th percentile, so a few
    extreme values cannot drive the result.
    """
    out = {}
    cap = orders["value"].quantile(0.999)
    for name, v in [("raw", orders["value"]), ("capped_99_9", orders["value"].clip(upper=cap))]:
        cancelled_total = v[orders["cancelled"]].sum()
        first_val = v.groupby(orders["attempt"]).first()
        lost = first_val[attempts["all_cancelled"]].sum()
        out[name] = {"cancelled_order_value_pkr": float(cancelled_total),
                     "lost_value_once_per_attempt_pkr": float(lost),
                     "share_not_lost": pct(1 - lost / cancelled_total)}
    out["cap_pkr"] = float(cap)
    return out


def switch_to_cod(orders, attempts):
    """Attempts that started with an online payment, failed at least once, then bought."""
    multi = attempts[attempts["first_online"] & (attempts["n_orders"] > 1) & attempts["bought"]]
    bought_orders = orders[orders["outcome"].eq("completed") & orders["attempt"].isin(multi.index)]
    paid_with = bought_orders.groupby("attempt")["payment"].first()
    return {"attempts": int(len(multi)),
            "bought_with_cod_pct": pct(paid_with.eq("cash_on_delivery").mean()),
            "bought_online_pct": pct(paid_with.isin(config.ONLINE_GROUPS).mean())}


# ------------------------------------------------------------- robustness checks
def placebo_follow_up(orders, links):
    """Is a quick re-order special to cancelled orders, or do people just buy twice?

    Share of orders that are followed by another order of the same product by
    the same customer within the window, split by what happened to the first order.
    If the retry story is right, this should be far higher after a cancellation.
    """
    followed = pd.Series(False, index=orders.index)
    followed.iloc[links["first"].unique()] = True
    return orders.assign(followed=followed).groupby("outcome")["followed"].mean()


def window_check(lines, orders):
    """Repeat the headline numbers with different retry windows."""
    rows = []
    for w in config.WINDOWS_TO_CHECK:
        o, a, _ = add_attempts(lines, orders, window_days=w)
        card = a["first_payment"].eq("card_or_bank")
        rows.append({"window_days": w,
                     "attempts": len(a),
                     "nothing_bought_all": pct(a["all_cancelled"].mean()),
                     "nothing_bought_card": pct(a.loc[card, "all_cancelled"].mean()),
                     "cancelled_orders_retried": pct(o.loc[o["cancelled"], "in_retry_chain"].mean())})
    return pd.DataFrame(rows)


def heavy_account_check(orders, attempts):
    """Drop accounts with very many orders (staff, resellers) and recompute."""
    counts = orders["customer_id"].value_counts()
    heavy = counts[counts > config.HEAVY_ACCOUNT_ORDERS].index
    o = orders[~orders["customer_id"].isin(heavy)]
    a = attempts[~attempts["customer_id"].isin(heavy)]
    return {"heavy_accounts": int(len(heavy)), "orders_removed": int(len(orders) - len(o)),
            "order_cancel_rate": pct(o["cancelled"].mean()),
            "attempt_nothing_bought": pct(a["all_cancelled"].mean()),
            "cancelled_orders_retried": pct(o.loc[o["cancelled"], "in_retry_chain"].mean())}


def year_check(orders, attempts):
    """Does the gap between the two measures hold in every year?"""
    t = pd.DataFrame({"order_cancel_rate": orders.groupby("year")["cancelled"].mean(),
                      "attempt_nothing_bought": attempts.groupby("year")["all_cancelled"].mean(),
                      "cancelled_orders_retried": orders[orders["cancelled"]].groupby("year")["in_retry_chain"].mean()})
    return (100 * t).round(1)


# ----------------------------------------------------------- disproved patterns
def trend_by_quarter(orders):
    """Pattern 1: 'cancellations are getting worse every year'.

    Compares the reported cancellation rate with the rate we would see if the
    mix of payment methods had stayed as it was in Jul-Dec 2016.
    """
    q = orders["order_date"].dt.to_period("Q")
    base_mix = orders.loc[orders["order_date"] < "2017-01-01", "payment"].value_counts(normalize=True)
    rows = []
    for period, g in orders.groupby(q):
        rates = g.groupby("payment")["cancelled"].mean()
        mix = base_mix.reindex(rates.index).fillna(0)
        rows.append({"quarter": str(period),
                     "reported": g["cancelled"].mean(),
                     "at_2016_payment_mix": (rates * mix).sum() / mix.sum(),
                     "online_share": g["online"].mean(),
                     "card_or_bank": rates.get("card_or_bank", np.nan),
                     "cash_on_delivery": rates.get("cash_on_delivery", np.nan),
                     "orders": len(g)})
    return pd.DataFrame(rows)


def trend_by_year(orders):
    base_mix = orders.loc[orders["year"] == 2016, "payment"].value_counts(normalize=True)
    rows = []
    for y, g in orders.groupby("year"):
        rates = g.groupby("payment")["cancelled"].mean()
        mix = base_mix.reindex(rates.index).fillna(0)
        rows.append({"year": int(y), "reported": pct(g["cancelled"].mean()),
                     "at_2016_payment_mix": pct((rates * mix).sum() / mix.sum()),
                     "online_share": pct(g["online"].mean()),
                     "card_or_bank": pct(rates["card_or_bank"]),
                     "cash_on_delivery": pct(rates["cash_on_delivery"])})
    return pd.DataFrame(rows)


def discount_check(orders):
    """Pattern 2: 'discounted orders get cancelled more'."""
    t = orders.groupby(["payment", "has_discount"])["cancelled"].agg(["mean", "size"]).unstack()
    t.loc["all", ("mean", False)] = orders.loc[~orders["has_discount"], "cancelled"].mean()
    t.loc["all", ("mean", True)] = orders.loc[orders["has_discount"], "cancelled"].mean()
    t.loc["all", ("size", False)] = (~orders["has_discount"]).sum()
    t.loc["all", ("size", True)] = orders["has_discount"].sum()
    share = orders.groupby("has_discount")["online"].mean()
    return t, share
