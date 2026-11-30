{# Render a one-row-per-day date series between two date expressions.
   start_date and end_date are SQL expressions (a literal date or a
   subquery over a staged model), so the spine always covers exactly
   the range the data covers and moves when the data moves. One row
   per day, named date_day, so time-based metrics have a complete
   axis even on days with no orders. DuckDB's generate_series builds
   the range and unnest turns it into rows. #}
{% macro date_spine(start_date, end_date) %}
    select
        unnest(
            generate_series(
                cast({{ start_date }} as date),
                cast({{ end_date }} as date),
                interval 1 day
            )
        ) as date_day
{% endmacro %}
