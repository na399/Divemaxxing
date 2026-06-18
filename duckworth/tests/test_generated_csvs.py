from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"

BANNED = [
    "hunt", "hunting", "shotgun", "ammo", "ammunition", "firearm",
    "decoy", "duck call", "blind", "camo", "camouflage", "waterfowl",
]


def test_generated_files_exist():
    assert (DATA / "synthetic_products.csv").exists()
    assert (DATA / "synthetic_sales_line_items.csv").exists()
    assert (DATA / "search_examples.csv").exists()


def test_no_hunting_terms():
    products = pd.read_csv(DATA / "synthetic_products.csv")
    text = (products.product_name.fillna("") + " " + products.product_description.fillna("") + " " + products.search_text.fillna("")).str.lower()
    hits = {term: int(text.str.contains(term, regex=False).sum()) for term in BANNED}
    assert not {term: count for term, count in hits.items() if count}


def test_sales_references_products():
    products = pd.read_csv(DATA / "synthetic_products.csv")
    sales = pd.read_csv(DATA / "synthetic_sales_line_items.csv")
    assert set(sales.product_id).issubset(set(products.product_id))
    assert sales.revenue.sum() > 0
    assert sales.margin.sum() > 0


def test_preset_examples_cover_distinct_use_cases():
    examples = pd.read_csv(DATA / "search_examples.csv")
    assert len(examples) >= 8
    assert examples.preset_id.is_unique
    assert {"baby_bath", "peking", "rainy", "office"}.issubset(set(examples.preset_id))
    expected_thresholds = {
        "baby_bath": 0.75,
        "nursery": 0.61,
        "peking": 0.65,
        "party": 0.64,
        "kitchen": 0.57,
        "rainy": 0.55,
        "mallard_decor": 0.72,
        "office": 0.69,
    }
    actual_thresholds = dict(zip(examples.preset_id, examples.default_threshold.round(2)))
    assert actual_thresholds == expected_thresholds


def test_sales_dates_regions_and_channels_are_demo_ready():
    sales = pd.read_csv(DATA / "synthetic_sales_line_items.csv", parse_dates=["order_date"])
    assert sales.order_date.min() <= pd.Timestamp("2025-01-01")
    assert sales.order_date.max() >= pd.Timestamp("2026-05-01")
    assert sales.region.nunique() >= 5
    assert {"web", "marketplace", "store", "wholesale"}.issubset(set(sales.channel))
    assert (sales.quantity > 0).all()
