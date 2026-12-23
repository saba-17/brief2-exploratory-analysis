"""Charts. Each one has a title that states the point, labelled axes, the
number of orders behind it and the data source, so it can be read on its own."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from . import config

BLUE, ORANGE, AQUA, GREY, LIGHT = "#257de0", "#f47230", "#00b894", "#9a9a9a", "#d9d9d9"
TEXT, TEXT2 = "#191919", "#666666"

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "axes.edgecolor": "#bbbbbb",
                     "axes.labelcolor": TEXT2, "xtick.color": TEXT2, "ytick.color": TEXT2,
                     "axes.spines.top": False, "axes.spines.right": False})


def _frame(fig, title, subtitle, note):
    fig.text(0.01, 0.97, title, fontsize=13.5, weight="bold", color=TEXT, va="top")
    fig.text(0.01, 0.905, subtitle, fontsize=10, color=TEXT2, va="top")
    fig.text(0.01, 0.015, note + "\n" + config.SOURCE_NOTE, fontsize=8, color=TEXT2, va="bottom")


def _save(fig, name):
    config.FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    path = config.FIGURES_DIR / name
    fig.savefig(path, dpi=160, facecolor="white")
    plt.close(fig)
    return path


def fig_orders_vs_attempts(rates):
    """Fig 1: cancelled share of orders vs. attempts that ended with nothing bought."""
    rows = ["all"] + config.MAIN_GROUPS
    labels = ["All payment types"] + [config.PAYMENT_LABELS[g] for g in config.MAIN_GROUPS]
    y = np.arange(len(rows))[::-1]
    a = 100 * rates.loc[rows, "order_cancel_rate"].values
    b = 100 * rates.loc[rows, "attempt_nothing_bought"].values
    fig, ax = plt.subplots(figsize=(10, 5.6))
    fig.subplots_adjust(left=0.2, right=0.95, top=0.74, bottom=0.2)
    h = 0.36
    ax.barh(y + h / 2, a, h - 0.04, color=BLUE, label="Counted per order (how it is reported now)")
    ax.barh(y - h / 2, b, h - 0.04, color=ORANGE, label="Counted per shopping attempt (retries joined)")
    for yy, v in zip(y + h / 2, a):
        ax.text(v + 0.8, yy, f"{v:.0f}%", va="center", fontsize=9, color=TEXT)
    for yy, v in zip(y - h / 2, b):
        ax.text(v + 0.8, yy, f"{v:.0f}%", va="center", fontsize=9, color=TEXT)
    ax.set_yticks(y, labels)
    ax.set_xlim(0, 80)
    ax.set_xlabel("Cancelled orders, or attempts that ended with nothing bought (%)")
    ax.xaxis.grid(True, color="#eeeeee"); ax.set_axisbelow(True)
    ax.legend(loc="upper center", bbox_to_anchor=(0.45, 1.13), ncol=2, frameon=False, fontsize=9)
    n_o, n_a = int(rates.loc["all", "orders"]), int(rates.loc["all", "attempts"])
    _frame(fig, f"The cancellation rate overstates lost sales: {a[0]:.0f}% of orders, but {b[0]:.0f}% of shopping attempts",
           "Blue: share of orders cancelled. Orange: share of shopping attempts where the customer bought nothing.\n"
           "An attempt joins orders by the same customer for the same product placed within 1 day of each other.",
           f"{n_o:,} orders with a final outcome = {n_a:,} shopping attempts. Payment type of an attempt = payment type of its first order.")
    return _save(fig, "fig1_orders_vs_attempts.png")


def fig_after_cancel(after):
    """Fig 2: what happened after each cancelled order."""
    rows = ["all"] + config.MAIN_GROUPS
    labels = ["All payment types"] + [config.PAYMENT_LABELS[g] for g in config.MAIN_GROUPS]
    parts = [("retried and bought", AQUA, "Retried, and bought in the end"),
             ("retried, never bought", BLUE, "Retried, but never bought"),
             ("not retried", LIGHT, "Not retried within a day")]
    y = np.arange(len(rows))[::-1]
    fig, ax = plt.subplots(figsize=(10, 5.4))
    fig.subplots_adjust(left=0.2, right=0.95, top=0.74, bottom=0.2)
    left = np.zeros(len(rows))
    for key, color, lab in parts:
        v = 100 * after.loc[rows, key].values
        ax.barh(y, v, 0.6, left=left, color=color, label=lab, edgecolor="white", linewidth=2)
        for yy, l, vv in zip(y, left, v):
            if vv >= 6:
                ax.text(l + vv / 2, yy, f"{vv:.0f}%", ha="center", va="center", fontsize=9,
                        color=TEXT if key == "not retried" else "white", weight="bold")
        left += v
    counts = after.loc[rows, "cancelled_orders"].astype(int).values
    ax.set_yticks(y, [f"{l}\n({c:,} cancelled)" for l, c in zip(labels, counts)])
    ax.set_xlim(0, 100); ax.set_xlabel("Share of cancelled orders (%)")
    ax.legend(loc="upper center", bbox_to_anchor=(0.45, 1.13), ncol=3, frameon=False, fontsize=9)
    _frame(fig, "Most cancelled orders are placed again by the same customer within a day",
           "For each cancelled order: did the same customer order the same product again within 1 day, and did that end in a purchase?",
           "Retried = part of a shopping attempt with 2 or more orders. Bought = at least one order in that attempt was completed.")
    return _save(fig, "fig2_after_cancel.png")


def fig_placebo(follow, n_by_outcome):
    """Fig 3: quick re-orders happen after cancellations, not after normal purchases."""
    order = ["cancelled", "refunded", "completed"]
    labels = {"cancelled": "Cancelled", "refunded": "Refunded / returned", "completed": "Completed"}
    v = 100 * follow.reindex(order).values
    fig, ax = plt.subplots(figsize=(9, 4.6))
    fig.subplots_adjust(left=0.22, right=0.95, top=0.74, bottom=0.22)
    y = np.arange(3)[::-1]
    ax.barh(y, v, 0.55, color=[BLUE, GREY, GREY])
    for yy, vv in zip(y, v):
        ax.text(vv + 0.8, yy, f"{vv:.0f}%", va="center", fontsize=10, color=TEXT, weight="bold")
    ax.set_yticks(y, [f"{labels[o]}\n({n_by_outcome[o]:,} orders)" for o in order])
    ax.set_xlim(0, max(v) * 1.2); ax.set_xlabel("Followed by an order for the same product within 1 day (%)")
    ax.xaxis.grid(True, color="#eeeeee"); ax.set_axisbelow(True)
    _frame(fig, "A quick re-order is a sign of a failed order, not of normal repeat buying",
           "Share of orders that the same customer followed with another order for the same product within 1 day,\n"
           "split by what happened to the first order.",
           "Check: if retries were just people buying the same thing twice, the three bars would be about the same.")
    return _save(fig, "fig3_reorder_check.png")


def fig_trend(trend):
    """Fig 4 (disproved pattern): the rise in cancellations is mostly a change in how people pay."""
    fig, ax = plt.subplots(figsize=(10, 5.6))
    fig.subplots_adjust(left=0.08, right=0.8, top=0.76, bottom=0.22)
    x = np.arange(len(trend))
    series = [("reported", BLUE, "All orders, as reported", "-"),
              ("at_2016_payment_mix", ORANGE, "All orders, if payment mix\nhad stayed as in 2016", "-"),
              ("card_or_bank", GREY, "Card / bank orders only", "--"),
              ("cash_on_delivery", GREY, "Cash on delivery only", ":")]
    for key, color, lab, ls in series:
        v = 100 * trend[key].values
        ax.plot(x, v, color=color, lw=2.2, ls=ls, marker="o", ms=5)
        ax.text(x[-1] + 0.15, v[-1], lab, va="center", fontsize=9, color=TEXT)
    ax.set_xticks(x, [q.replace("Q", " Q") for q in trend["quarter"]], fontsize=8.5)
    ax.set_ylim(0, 85); ax.set_ylabel("Orders cancelled (%)")
    ax.yaxis.grid(True, color="#eeeeee"); ax.set_axisbelow(True)
    first, last = trend.iloc[0], trend.iloc[-1]
    _frame(fig, "Disproved: \"cancellations keep getting worse\"",
           f"The reported rate rose from {100*first.reported:.0f}% to {100*last.reported:.0f}%, but neither card nor cash-on-delivery orders show a steady rise.\n"
           f"What changed is the mix: online payments went from {100*first.online_share:.0f}% to {100*last.online_share:.0f}% of orders. At the 2016 mix the rate stays between "
           f"{100*trend.at_2016_payment_mix.min():.0f}% and {100*trend.at_2016_payment_mix.max():.0f}%.",
           "2016 Q3 and 2018 Q3 are part quarters (data runs Jul 2016 - Aug 2018). The orange line keeps each payment type's own\n"
           "cancellation rate for that quarter, but weights them by the Jul-Dec 2016 payment mix.")
    return _save(fig, "fig4_disproved_trend.png")


def fig_discount(disc, online_share):
    """Fig 5 (disproved pattern): discounts do not cause cancellations."""
    rows = ["all"] + config.MAIN_GROUPS
    labels = ["All payment types"] + [config.PAYMENT_LABELS[g] for g in config.MAIN_GROUPS]
    m = 100 * disc["mean"]
    y = np.arange(len(rows))[::-1]
    fig, ax = plt.subplots(figsize=(10, 5.6))
    fig.subplots_adjust(left=0.2, right=0.95, top=0.76, bottom=0.2)
    h = 0.36
    a, b = m.loc[rows, False].values, m.loc[rows, True].values
    ax.barh(y + h / 2, a, h - 0.04, color=GREY, label="No discount")
    ax.barh(y - h / 2, b, h - 0.04, color=BLUE, label="With a discount")
    for yy, v in list(zip(y + h / 2, a)) + list(zip(y - h / 2, b)):
        ax.text(v + 0.8, yy, f"{v:.0f}%", va="center", fontsize=9, color=TEXT)
    ax.set_yticks(y, labels); ax.set_xlim(0, 95); ax.set_xlabel("Orders cancelled (%)")
    ax.xaxis.grid(True, color="#eeeeee"); ax.set_axisbelow(True)
    ax.legend(loc="lower right", frameon=False, fontsize=9)
    _frame(fig, "Disproved: \"discounted orders get cancelled more\"",
           "Overall, discounted orders look worse. But inside each of the four main payment types they are cancelled less often.\n"
           "The overall gap appears because most discounts were given on online payments, which are cancelled more anyway.",
           f"Discount = order has a discount amount above zero. {100*online_share[True]:.0f}% of discounted orders were paid online,\n"
           f"against {100*online_share[False]:.0f}% of orders without a discount.")
    return _save(fig, "fig5_disproved_discount.png")
