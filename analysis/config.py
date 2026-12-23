"""Paths and the few settings the analysis depends on, kept in one place."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_FILE = ROOT / "data" / "pakistan_ecommerce_clean.csv"   # output of brief 1
FIGURES_DIR = ROOT / "reports" / "figures"
RESULTS_FILE = ROOT / "reports" / "results.json"

# Two orders are treated as the same shopping attempt when the same customer
# orders the same product (SKU) again within this many days.
RETRY_WINDOW_DAYS = 1

# Other windows used only to check that the finding does not depend on the choice.
WINDOWS_TO_CHECK = [0, 1, 3, 7]

# Accounts with more than this many orders look like staff, reseller or
# corporate accounts, not normal shoppers. Used in one robustness check.
HEAVY_ACCOUNT_ORDERS = 100

# Order outcomes kept. "open" (4,191 orders still in progress) and "unknown"
# (15 orders) have no final outcome yet, so they cannot be counted either way.
FINAL_OUTCOMES = ["completed", "cancelled", "refunded"]

# Payment groups where the customer pays online before delivery.
ONLINE_GROUPS = ["card_or_bank", "mobile_wallet", "voucher"]

PAYMENT_LABELS = {
    "cash_on_delivery": "Cash on delivery",
    "card_or_bank": "Card / bank transfer",
    "mobile_wallet": "Mobile wallet",
    "voucher": "Payment voucher",
    "store_credit": "Store credit",
    "internal": "Internal",
}
# The four payment types shown in charts (the other two are tiny).
MAIN_GROUPS = ["cash_on_delivery", "card_or_bank", "mobile_wallet", "voucher"]

SOURCE_NOTE = ("Source: Pakistan Largest Ecommerce Dataset (CHISEL Lab, LUMS), "
               "orders Jul 2016 - Aug 2018, cleaned with the brief 1 pipeline.")
