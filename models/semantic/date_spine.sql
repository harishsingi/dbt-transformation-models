{{ config(materialized='view') }}

-- One row per calendar day from the first order date to the last, so
-- time-based metrics always have a complete axis, including days with
-- no orders. The range comes from the data itself, not a hardcoded
-- window, so regenerating the seeds moves the spine with it. This is
-- the time spine the semantic layer joins every time dimension to.
{{ date_spine(
    "(select min(order_date) from " ~ ref('stg_orders') ~ ")",
    "(select max(order_date) from " ~ ref('stg_orders') ~ ")"
) }}
