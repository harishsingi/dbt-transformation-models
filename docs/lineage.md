{% docs metric_lineage_revenue %}

## Lineage: total_net_revenue, from raw seed to metric

One metric, traced all the way back to the raw data. Every step is
a model in this project; nothing in the chain is computed twice or
defined in two places.

```
raw_orders (seed) ─┐
                   ├─► stg_orders ─► int_orders_enriched ─► fct_orders ─► total_net_revenue
raw_order_items ───┤          (status unified,        (lines joined,         (fulfilled only,   (metric: sum of
raw_products ──────┘           cents to dollars)        revenue/cost/profit     net_revenue)
                                                    per order, discount
                                                    capped at gross)
raw_customers ──► stg_customers ─► int_customer_order_history ─► dim_customers ─► total_lifetime_revenue
```

### Step by step

1. **Seeds — `raw_orders`, `raw_order_items`, `raw_products`,
   `raw_customers`.** Synthetic CSVs loaded by `dbt seed` into the
   `raw` schema. Prices are in cents, status spellings vary
   (`complete`, `done`, `canceled`), and discounts can exceed an
   order's value. Nothing downstream ever reads these tables
   directly.
2. **Staging — `stg_orders`, `stg_order_items`, `stg_products`,
   `stg_customers`.** Types cast, names and emails normalized,
   status spellings unified to `completed`, `shipped`, `cancelled`,
   `refunded` (`order_status_label`), prices converted from cents
   to dollars (`cents_to_dollars`), and invalid line items filtered
   out. This is the only place raw values are cleaned.
3. **Intermediate — `int_orders_enriched`.** Order lines join to
   products for cost, then revenue, cost, profit, and discount roll
   up to one row per order. The discount is capped at gross revenue
   (`capped_discount`), so net revenue can never go negative, and
   the applied discount is kept as its own column so the cap is
   auditable.
4. **Marts — `fct_orders`.** One row per fulfilled order
   (`completed` or `shipped` only, from the `fulfilled_statuses`
   var). `net_revenue` here is gross revenue minus the discount
   actually applied. A surrogate key (`order_sk`, via
   `surrogate_key`) gives every order a stable key, and the gross
   margin percent uses `safe_divide`, so a zero-revenue order
   yields null, not an error.
5. **Semantic layer — `orders` semantic model, `total_net_revenue`
   metric.** The model points at `fct_orders` and defines one
   measure, `net_revenue` (sum of `net_revenue`). The metric
   `total_net_revenue` is that measure, nothing more. Any dashboard
   or analyst asking for total net revenue gets this definition.
   `average_order_value` is `total_net_revenue / order_count`,
   and `gross_margin_pct` is `total_gross_profit /
   total_gross_revenue`, both as ratio metrics, so the division
   happens once, here, not once per query.
6. **Time — `date_spine`.** One row per calendar day from the
   first order date to the last, built by the `date_spine` macro.
   Time-based queries join the order date to this spine, so a day
   with no orders still appears on the axis instead of vanishing.

### Why this matters

Before this chain, every analyst recomputed the joins, the currency
conversion, and the "what counts as a completed order" rule, and
every recomputation drifted. Now revenue has exactly one definition
per layer, each layer is tested, and the lineage above is the proof:
if a dashboard number looks wrong, follow the chain backwards and
the layer where it breaks is the layer to fix.

{% enddocs %}
