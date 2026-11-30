{# Divide two values, returning null instead of failing when the
   denominator is zero or null. A ratio over an empty group (zero
   orders, zero revenue) is "no value", not an error and not zero:
   zero would claim the ratio was measured and came out as nothing,
   null says it was never measured. Null in, null out. #}
{% macro safe_divide(numerator, denominator) %}
    case
        when {{ denominator }} is null or {{ denominator }} = 0 then null
        else cast({{ numerator }} as double) / cast({{ denominator }} as double)
    end
{% endmacro %}
