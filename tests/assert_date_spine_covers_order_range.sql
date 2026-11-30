-- The date spine must cover the whole order range with no gaps:
-- its first day is the first order date, its last day is the last
-- order date, and its row count is exactly the number of days in
-- between, inclusive. Any row returned here is a failure.
select 1 as failures
where (select min(date_day) from {{ ref('date_spine') }})
    != (select min(order_date) from {{ ref('stg_orders') }})
   or (select max(date_day) from {{ ref('date_spine') }})
    != (select max(order_date) from {{ ref('stg_orders') }})
   or (select count(*) from {{ ref('date_spine') }})
    != (select date_diff('day', min(order_date), max(order_date)) + 1
        from {{ ref('stg_orders') }})
