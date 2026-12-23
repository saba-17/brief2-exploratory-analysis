"""Group orders into shopping attempts.

Idea in plain words: if a customer orders a product, and then orders the same
product again within a day, the two orders are most likely one purchase that
the customer tried twice (for example because the first online payment failed).
We join such orders into one "shopping attempt".

How: think of every order as a dot. Draw a line between two dots when the same
customer ordered the same product within RETRY_WINDOW_DAYS. Every group of
connected dots is one attempt. scipy's connected_components finds the groups.
"""
import numpy as np
import pandas as pd
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

from . import config


def retry_links(lines, orders, window_days=config.RETRY_WINDOW_DAYS):
    """Pairs of orders (earlier, later) that look like the same purchase tried again.

    For each customer and product, orders are put in time order, and each order
    is linked to the next one if it came within window_days.
    """
    pos = pd.Series(np.arange(len(orders)), index=orders["order_id"])
    pairs = (lines[["order_id", "sku"]].drop_duplicates()
             .merge(orders[["order_id", "customer_id", "order_date", "order_no"]], on="order_id")
             .sort_values(["customer_id", "sku", "order_date", "order_no"]))
    nxt = pairs.groupby(["customer_id", "sku"]).shift(-1)
    gap = (nxt["order_date"] - pairs["order_date"]).dt.days
    is_link = nxt["order_id"].notna() & (gap <= window_days) & (nxt["order_id"] != pairs["order_id"])
    links = pd.DataFrame({"first": pos[pairs.loc[is_link, "order_id"]].values,
                          "second": pos[nxt.loc[is_link, "order_id"]].values})
    return links.drop_duplicates()


def label_attempts(orders, links):
    """Give every order an attempt number (orders joined by links share one)."""
    n = len(orders)
    graph = coo_matrix((np.ones(len(links)), (links["first"], links["second"])), shape=(n, n))
    _, attempt = connected_components(graph, directed=False)
    return attempt


def build_attempts(orders):
    """One row per shopping attempt, with how it started and how it ended."""
    g = orders.groupby("attempt")
    attempts = pd.DataFrame({
        "n_orders": g.size(),
        "customer_id": g["customer_id"].first(),
        "first_payment": g["payment"].first(),      # orders are already in time order
        "last_payment": g["payment"].last(),
        "first_value": g["value"].first(),
        "bought": g["outcome"].apply(lambda s: s.eq("completed").any()),
        "all_cancelled": g["cancelled"].all(),
        "year": g["year"].first(),
    })
    attempts["first_online"] = attempts["first_payment"].isin(config.ONLINE_GROUPS)
    return attempts


def add_attempts(lines, orders, window_days=config.RETRY_WINDOW_DAYS):
    """Return orders with an 'attempt' column and the attempts table."""
    orders = orders.copy()
    links = retry_links(lines, orders, window_days)
    orders["attempt"] = label_attempts(orders, links)
    size = orders.groupby("attempt")["order_id"].transform("size")
    orders["in_retry_chain"] = size > 1
    attempts = build_attempts(orders)
    orders["attempt_bought"] = orders["attempt"].map(attempts["bought"])
    return orders, attempts, links
