-- safe_divide must return null, not an error and not zero, when the
-- denominator is zero or null. Any row returned here is a failure.
select 1 as failures
where {{ safe_divide(10, 0) }} is not null
   or {{ safe_divide(10, 'null') }} is not null
   or {{ safe_divide(10, 2) }} != 5
