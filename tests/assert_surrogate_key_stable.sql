-- surrogate_key must be deterministic (same input, same key), never
-- null, and must keep neighbouring values apart: "a|bc" and "ab|c"
-- are different keys. Any row returned here is a failure.
select 1 as failures
where {{ surrogate_key(["'a'", "'bc'"]) }} != {{ surrogate_key(["'a'", "'bc'"]) }}
   or {{ surrogate_key(["'a'", "'bc'"]) }} is null
   or {{ surrogate_key(["'a'", "'bc'"]) }} = {{ surrogate_key(["'ab'", "'c'"]) }}
