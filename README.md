# Are cancelled orders really lost sales?

Exploratory analysis of about 400,000 orders from one of Pakistan's largest online
stores (July 2016 to August 2018). It uses the clean data from my
[brief 1 cleaning pipeline](https://github.com/saba-17/brief1-cleaning-pipeline).

![Cancellation rate per order vs per shopping attempt](reports/figures/fig1_orders_vs_attempts.png)

## The finding in plain words

The store's cancellation number makes lost sales look much bigger than they are.

When an online payment fails, the customer often just places the same order again,
sometimes three or four times in one day. Each try is counted as a separate cancelled
order. So:

- The report says **36% of orders are cancelled**. Counted per shopping attempt, only
  **24% of attempts end with nothing bought**.
- **63% of cancelled orders** are followed by the same customer ordering the same product
  within a day, and **27% of all cancelled orders end in a purchase** on a later try.
- About **half of the PKR 2.4 billion in "cancelled order value"** is the same basket counted
  again, or a basket that was bought in the end. The truly lost value is about **PKR 1.2 billion**.
- Card/bank customers need **1.7 orders per shopping attempt** on average, against 1.2 for
  cash on delivery. The online payment step is where people get stuck, and it costs them
  repeated tries.

The problem is real, just in a different place: not "customers walk away after ordering",
but "customers fight with the payment step and many still give up".

## Who this is for and the question

| | |
|---|---|
| Stakeholder | Head of operations / payments at the store, who gets a monthly "cancellation rate" |
| What they already believe | About a third of orders (two thirds of card orders) are cancelled, and those sales are lost |
| Question | When an order is cancelled, is that sale really lost? |

## Hypothesis

> Many cancelled orders are not lost sales. The same customer places the same product again
> soon after (for example after a failed online payment), so counting cancelled orders
> counts one shopping trip several times and overstates lost sales.

If this is true, we should see:

1. cancelled orders followed by a new order for the same product by the same customer, very soon;
2. this happening much more after a cancellation than after a normal completed order;
3. a clearly lower "lost" rate once retries are joined together;
4. the result not depending on small choices I made.

## Evidence

**How retries are joined.** If the same customer orders the same product (SKU) again within
1 day, the two orders belong to one **shopping attempt**. Chains are followed, so four tries
become one attempt. An attempt **bought nothing** if every order in it was cancelled.
The data has dates but no times, so 1 day is the tightest window possible.

A real example from the data (customer 601, 7 July 2016): four card orders for the same
PKR 3,300 product are cancelled, and the fifth, placed the same day, is completed. The report
counts this as 4 cancellations. It was one sale.

| Payment type (of the first order) | Orders cancelled | Attempts with nothing bought | Orders per attempt |
|---|---|---|---|
| Card / bank transfer | 66.6% | 49.1% | 1.74 |
| Mobile wallet | 57.5% | 41.8% | 1.64 |
| Payment voucher | 42.7% | 42.4% | 1.73 |
| Cash on delivery | 7.7% | 6.2% | 1.16 |
| **All** | **36.4%** | **24.4%** | **1.42** |

405,863 orders with a final outcome become 286,604 shopping attempts.

Payment vouchers barely change (42.7% to 42.4%). Voucher customers do retry, but their retries
rarely end in a purchase (19% of cancelled voucher orders, against 28% for card/bank and 34% for
mobile wallets), so joining them hardly moves the share. For vouchers the cancellations really
are lost sales.

![What happened after each cancelled order](reports/figures/fig2_after_cancel.png)

Of the 147,533 cancelled orders: 27% were retried and bought in the end, 36% were retried but
never bought, and 37% were not retried within a day.

**Money.** Cancelled orders add up to PKR 2.43 billion. Counting each attempt that bought
nothing once (value of its first order) gives PKR 1.20 billion, so **51% of the cancelled value
is not lost money**. With order values capped at the 99.9th percentile (PKR 233,398) the answer
is the same (51%).

**Where people end up paying.** Of 26,626 attempts that started online, failed at least once and
then bought, 85% finally paid online again and 15% switched to cash on delivery. Most people
keep trying the same way until it works.

## Checks I ran on the finding

| Check | Why | Result |
|---|---|---|
| Re-order rate after cancelled vs completed orders | If retries were just people buying the same thing twice, the rate would be the same after any order | 50% of cancelled orders are followed by a same-product order within a day, against 18% of completed and 14% of refunded orders |
| Window of 0, 1, 3, 7 days | The 1-day window is my choice | "Nothing bought" is 25.9%, 24.4%, 23.9%, 23.7%. Same story with every window, even same-day only |
| Remove 206 accounts with over 100 orders (56,681 orders) | They may be staff, resellers or corporate accounts | 36.9% of orders cancelled vs 25.1% of attempts. Unchanged |
| Each year separately | Could be one odd period | 2016: 28.6% vs 17.8%. 2017: 34.4% vs 22.2%. 2018: 46.7% vs 35.0%. About 62-65% of cancelled orders are retried in every year |

![Re-order rate by outcome of the first order](reports/figures/fig3_reorder_check.png)

## Patterns that looked promising and fell apart

### 1. "Cancellations are getting worse every year" (disproved)

The reported cancellation rate climbs from 29% in 2016 to 47% in 2018 (23% to 51% by quarter).
That looks like the store or its couriers getting worse. It is mostly not true.

- Card/bank orders were **not** getting worse: 78% cancelled in 2016, 66% in 2017, 63% in 2018.
- What changed is how people paid: online payments grew from 39% to 71% of orders, and online
  orders are cancelled far more often (and retried more).
- Keeping each year's own rates but using the 2016 payment mix gives 28.6%, 28.0%, 31.1%.
  So about 15 of the 18 points of the rise come from the payment mix.
- What is left is small but real: cash-on-delivery cancellations rose from 5.8% to 10.5%.
  That is worth watching on its own.

![Cancellation rate by quarter, reported vs fixed payment mix](reports/figures/fig4_disproved_trend.png)

### 2. "Discounted orders get cancelled more" (disproved)

Overall, orders with a discount are cancelled more: 44.4% against 32.0%. Inside each of the
four main payment types it is the other way round (card/bank 53% vs 80%, mobile wallet 50% vs
70%, voucher 38% vs 66%, cash on delivery 5.6% vs 7.9%). The overall gap appears because 90% of
discounted orders were paid online, against 35% of orders without a discount.

I would not say discounts *reduce* cancellations either: some discounts here may be card or
wallet promotions that only apply once a payment goes through, so a discount could be a result of
a successful payment rather than a cause. All I can say is that discounts do not explain cancellations.

![Cancellation rate with and without discount, by payment type](reports/figures/fig5_disproved_discount.png)

## What the stakeholder should do

1. **Report cancellations per shopping attempt, next to the per-order number.** The per-order
   number counts failed payment tries, not lost customers. Use "attempts with nothing bought"
   and "lost value counted once" for decisions about lost sales.
2. **Treat the online payment step as the problem to fix.** Card/bank customers need 1.7 tries
   per purchase and 49% still give up. Look at gateway failures, and offer cash on delivery
   straight after a failed payment (only 15% switch today, perhaps because they are not offered it).
3. **Do not blame the rising cancellation rate on operations or on discounts.** Most of the rise
   is the move to online payment. Watch the smaller real rise in cash-on-delivery cancellations
   separately.

## Limits

- **No times, only dates.** I cannot tell which order came first on the same day, so I use the
  order number, which goes up over time.
- **Same product, same customer.** A retry with a different size or colour has a different SKU and
  is not joined, so the true number of retries is probably a bit higher.
- **Some joins are real repeat purchases.** 18% of completed orders are also followed by a
  same-product order within a day. So a small part of what I call retries is normal buying.
  This is why I compare against completed orders in the checks.
- **I do not know why each order was cancelled.** The data has no reason column. "Failed online
  payment" is the most likely reason for quick retries, but it is an inference, not a recorded fact.
- **Customer IDs may be shared** (family accounts, office accounts). The check without heavy
  accounts suggests this does not change the result.
- **Old data** (2016-2018) from one store. The method carries over; the exact numbers may not.

## Charts

All charts are in `reports/figures/`. Each has a title that states the point, labelled axes,
the number of orders behind it and the data source, so it can be read without this page.

| File | Shows |
|---|---|
| `fig1_orders_vs_attempts.png` | Cancelled share per order vs per shopping attempt, by payment type |
| `fig2_after_cancel.png` | What happened after each cancelled order |
| `fig3_reorder_check.png` | Quick re-orders after cancelled vs completed vs refunded orders |
| `fig4_disproved_trend.png` | Disproved pattern 1: the rising trend is the payment mix |
| `fig5_disproved_discount.png` | Disproved pattern 2: discounts and cancellations |

## Decisions I made, and why

| Decision | Why |
|---|---|
| Work at order level, not line level | Cancellation is decided per order. All lines of an order share one status (checked in brief 1) |
| Keep only completed, cancelled and refunded orders | "Open" (4,191) and "unknown" (15) orders have no final outcome yet |
| An attempt "bought" only if one of its orders was completed | A refunded order is a return, which is a different problem, so it counts as neither bought nor cancelled |
| Join orders by same customer + same SKU within 1 day | Narrowest rule that catches retries; checked with 0, 3 and 7 days |
| Use a graph (connected components) to join chains | So 4 tries become one attempt, not 3 pairs |
| Give each attempt the payment type of its first order | That is how the customer started. 91% of retries of a voucher order are also voucher orders, so this choice changes little |
| Use order value from line values, not `order_grand_total` | `order_grand_total` repeats on every line (noted in brief 1) |
| Cap values at the 99.9th percentile only as a check | Very large orders were kept in brief 1 because I could not prove they were wrong |

## Run it

```bash
pip install -r requirements.txt
# 1. make the clean data with the brief 1 pipeline, then copy it here:
#    data/pakistan_ecommerce_clean.csv
# 2. run everything (about 2 minutes):
python run_analysis.py
# or open the step-by-step story:
jupyter notebook notebooks/exploration.ipynb
```

`run_analysis.py` writes `reports/results.json` (every number in this README) and the five charts.
You can also point it at the clean file directly: `python run_analysis.py --data <path>`.

## What is in the repo

```
run_analysis.py            the one command
analysis/
  config.py                paths, the 1-day window and other settings
  load.py                  clean lines -> one row per order
  attempts.py              joins retries into shopping attempts
  findings.py              every number and every check
  charts.py                the five charts
notebooks/exploration.ipynb  the analysis told step by step, with outputs
reports/
  results.json             all results
  figures/                 the charts
data/                      clean data from brief 1 (not stored in git)
```

## Data

Pakistan Largest Ecommerce Dataset, published by CHISEL Lab, LUMS, on the Pakistan Open Data
Portal (https://opendata.com.pk/dataset/pakistan-largest-ecommerce-dataset). The licence is not
stated there, so the data is not included in this repo.
