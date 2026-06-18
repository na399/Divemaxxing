#!/usr/bin/env python3
"""Validate the generated DuckWorth CSVs without requiring MotherDuck.

This catches the boring failures first, which is cheaper than discovering them inside a public-preview dashboard like a tiny data-themed tragedy.
"""
from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd

BANNED_TERMS = [
    "hunt", "hunting", "hunter", "shotgun", "gun", "rifle", "ammo", "ammunition",
    "firearm", "decoy", "duck call", "blind", "camo", "camouflage", "waterfowl",
    "wader", "skeet", "shotgun shell", "shotshell", "choke tube", "12 gauge",
]


def main() -> None:
    root = Path(__file__).resolve().parents[1]
    parser = argparse.ArgumentParser()
    parser.add_argument("--data-dir", type=Path, default=root / "data")
    args = parser.parse_args()

    products = pd.read_csv(args.data_dir / "synthetic_products.csv")
    sales = pd.read_csv(args.data_dir / "synthetic_sales_line_items.csv")
    examples = pd.read_csv(args.data_dir / "search_examples.csv")

    required_product_cols = {"product_id", "product_name", "product_family", "product_description", "search_text", "price", "unit_cost"}
    required_sales_cols = {"order_id", "line_id", "order_date", "product_id", "quantity", "revenue", "margin", "region", "channel"}
    missing_products = required_product_cols - set(products.columns)
    missing_sales = required_sales_cols - set(sales.columns)
    if missing_products:
        raise SystemExit(f"Missing product columns: {sorted(missing_products)}")
    if missing_sales:
        raise SystemExit(f"Missing sales columns: {sorted(missing_sales)}")

    bad_ids = set(sales.product_id) - set(products.product_id)
    if bad_ids:
        raise SystemExit(f"Sales rows reference unknown product IDs: {list(sorted(bad_ids))[:5]}")

    text = (products.product_name.fillna("") + " " + products.product_description.fillna("") + " " + products.search_text.fillna("")).str.lower()
    hits = {term: int(text.str.contains(term, regex=False).sum()) for term in BANNED_TERMS}
    hits = {term: count for term, count in hits.items() if count}
    if hits:
        raise SystemExit(f"Banned hunting/weapon-adjacent terms found: {hits}")

    if (sales.revenue < 0).any() or (sales.margin.isna()).any():
        raise SystemExit("Invalid revenue or margin values")

    print("DuckWorth synthetic data validation passed.")
    print(f"Products: {len(products):,}")
    print(f"Sales line items: {len(sales):,}")
    print(f"Preset searches: {len(examples):,}")
    print(f"Revenue: ${sales.revenue.sum():,.2f}")
    print(f"Margin: ${sales.margin.sum():,.2f}")


if __name__ == "__main__":
    main()
