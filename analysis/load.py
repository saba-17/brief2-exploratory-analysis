"""Load the clean line-level file and turn it into one row per order."""
import pandas as pd

from . import config


def load_lines(path=config.DATA_FILE):
    """One row per product inside an order (as produced by brief 1)."""
    cols = ["order_id", "item_id", "order_date", "customer_id", "status_group", "sku",
            "category", "line_value", "discount_amount", "payment_group"]
    lines = pd.read_csv(path, usecols=cols, dtype={"order_id": str}, low_memory=False)
    lines["order_date"] = pd.to_datetime(lines["order_date"])
    return lines


def build_orders(lines):
    """One row per order.

    Every line of an order shares the same date, customer, status and payment
    method (brief 1 checked this), so taking the first value is safe.
    Order value is the sum of line values (price x quantity), not
    order_grand_total, which is repeated on every line.
    """
    orders = (lines.groupby("order_id")
              .agg(order_date=("order_date", "first"),
                   customer_id=("customer_id", "first"),
                   outcome=("status_group", "first"),
                   payment=("payment_group", "first"),
                   value=("line_value", "sum"),
                   discount=("discount_amount", "sum"),
                   n_products=("sku", "nunique"))
              .reset_index())
    # Keep orders with a final outcome and a known customer (9 orders have none).
    keep = orders["outcome"].isin(config.FINAL_OUTCOMES) & orders["customer_id"].notna()
    orders = orders[keep].copy()
    # Order numbers go up over time, so they break ties between same-day orders.
    orders["order_no"] = pd.to_numeric(orders["order_id"].str.split("-").str[0])
    orders = orders.sort_values(["order_date", "order_no"]).reset_index(drop=True)
    orders["cancelled"] = orders["outcome"].eq("cancelled")
    orders["online"] = orders["payment"].isin(config.ONLINE_GROUPS)
    orders["has_discount"] = orders["discount"] > 0
    orders["year"] = orders["order_date"].dt.year
    return orders
