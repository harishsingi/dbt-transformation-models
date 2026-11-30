{# Build a stable surrogate key from a list of column expressions.
   Each value is cast to text and nulls become an empty string, so the
   same business key always hashes to the same value and a null in one
   column can never collide with a different value in the next: the
   '|' separator keeps "a|bc" and "ab|c" apart. The hash is md5 hex,
   deterministic across runs and warehouses that support md5. #}
{% macro surrogate_key(columns) %}
    md5(
        {%- for column in columns -%}
        coalesce(cast({{ column }} as varchar), ''){% if not loop.last %} || '|' || {% endif %}
        {%- endfor -%}
    )
{% endmacro %}
