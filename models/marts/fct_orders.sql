{{ config(materialized='table') }}

select
    {{ surrogate_key(['order_id']) }} as order_sk,
    order_id,
    customer_id,
    order_date,
    status,
    channel,
    line_count,
    total_units,
    gross_revenue,
    total_cost,
    gross_profit,
    {{ safe_divide('gross_profit', 'gross_revenue') }} as gross_margin_pct,
    discount_amount,
    discount_applied,
    net_revenue,
    unknown_product_lines
from {{ ref('int_orders_enriched') }}
where status in {{ fulfilled_statuses_list() }}
