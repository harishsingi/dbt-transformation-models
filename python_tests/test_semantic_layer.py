"""Checks for the semantic layer and the hand-written utility macros.

Stdlib unittest only, no extra dependencies:
    python -m unittest discover -s python_tests -v

Guards: the semantic YAML parses and its metrics reference measures
that exist on the semantic models; the date spine model uses the
date_spine macro; safe_divide and surrogate_key exist, are used in
at least two models each, and no model still divides with a bare
nullif pattern; the lineage doc traces revenue from the seeds to the
metric.
"""

import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent


def read(rel):
    return (REPO / rel).read_text()


class TestSemanticLayer(unittest.TestCase):
    def setUp(self):
        try:
            import yaml
        except ImportError:
            self.skipTest("pyyaml not installed")
        self.semantic = yaml.safe_load(read("models/semantic/_semantic.yml"))

    def test_time_spine_defined(self):
        models = self.semantic["models"]
        self.assertEqual(len(models), 1)
        self.assertEqual(models[0]["name"], "date_spine")
        self.assertEqual(
            models[0]["time_spine"]["standard_granularity_column"], "date_day"
        )

    def test_semantic_models_reference_real_models(self):
        models = {m["name"] for m in self.semantic["semantic_models"]}
        self.assertEqual(models, {"orders", "customers"})
        for sm in self.semantic["semantic_models"]:
            self.assertTrue(sm["model"].startswith("ref('"))
            self.assertTrue(sm["measures"])
            self.assertTrue(sm["entities"])

    def test_metrics_reference_existing_measures(self):
        measures = {}
        for sm in self.semantic["semantic_models"]:
            for measure in sm["measures"]:
                measures.setdefault(measure["name"], 0)
                measures[measure["name"]] += 1
        metric_names = set()
        for metric in self.semantic["metrics"]:
            metric_names.add(metric["name"])
            params = metric["type_params"]
            if metric["type"] == "simple":
                self.assertIn(params["measure"], measures, metric["name"])
            elif metric["type"] == "ratio":
                self.assertIn(params["numerator"], metric_names | set(m["name"] for m in self.semantic["metrics"]), metric["name"])
                self.assertIn(params["denominator"], metric_names | set(m["name"] for m in self.semantic["metrics"]), metric["name"])
        for expected in (
            "total_net_revenue",
            "total_gross_revenue",
            "order_count",
            "average_order_value",
            "gross_margin_pct",
            "total_lifetime_revenue",
            "customer_count",
        ):
            self.assertIn(expected, metric_names)

    def test_date_spine_model_uses_macro(self):
        sql = read("models/semantic/date_spine.sql")
        self.assertIn("date_spine(", sql)
        self.assertIn("ref('stg_orders')", sql)
        self.assertIn("config(materialized='view')", sql)


class TestUtilityMacros(unittest.TestCase):
    def test_macros_exist(self):
        for name in ("safe_divide", "surrogate_key", "date_spine"):
            self.assertTrue((REPO / f"macros/{name}.sql").is_file(), name)

    def test_safe_divide_used_in_two_models(self):
        users = [
            rel
            for rel in ("models/marts/fct_orders.sql", "models/marts/mart_daily_revenue.sql")
            if "safe_divide(" in read(rel)
        ]
        self.assertEqual(len(users), 2)

    def test_surrogate_key_used_in_two_models(self):
        users = [
            rel
            for rel in ("models/marts/fct_orders.sql", "models/marts/dim_customers.sql")
            if "surrogate_key(" in read(rel)
        ]
        self.assertEqual(len(users), 2)

    def test_no_bare_nullif_division_left_in_marts(self):
        for rel in ("models/marts/fct_orders.sql", "models/marts/mart_daily_revenue.sql"):
            self.assertNotIn("nullif(", read(rel), rel)

    def test_macro_behaviour_tests_exist(self):
        for name in (
            "assert_safe_divide_zero_denominator.sql",
            "assert_surrogate_key_stable.sql",
            "assert_date_spine_covers_order_range.sql",
        ):
            self.assertTrue((REPO / "tests" / name).is_file(), name)


class TestLineageDoc(unittest.TestCase):
    def test_lineage_traces_revenue_from_seeds_to_metric(self):
        doc = read("docs/lineage.md")
        for token in (
            "raw_orders",
            "raw_order_items",
            "stg_orders",
            "int_orders_enriched",
            "fct_orders",
            "total_net_revenue",
            "date_spine",
        ):
            self.assertIn(token, doc, token)


if __name__ == "__main__":
    unittest.main()
