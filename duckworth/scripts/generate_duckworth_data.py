#!/usr/bin/env python3
"""Generate synthetic DuckWorth retail data.

DuckWorth is a demo dataset for semantic product search + sales analytics.
It intentionally excludes hunting, weapon, ammo, decoy, duck-call, and camouflage products.

The generated files are deterministic by default:
  data/synthetic_products.csv
  data/synthetic_sales_line_items.csv
  data/search_examples.csv
  data/data_dictionary.csv

Big O:
  Product generation: O(P)
  Sales generation: O(P * M + L), where P=products, M=months, L=sales line items.
"""
from __future__ import annotations

import argparse
import csv
import math
import random
from dataclasses import dataclass
from datetime import date, datetime, timedelta
from pathlib import Path
from typing import Dict, Iterable, List, Tuple

import numpy as np
import pandas as pd

BANNED_TERMS = {
    "hunt", "hunting", "hunter", "shotgun", "gun", "rifle", "ammo", "ammunition",
    "firearm", "firearms", "decoy", "decoys", "duck call", "call lanyard", "blind",
    "camo", "camouflage", "waterfowl", "wader", "waders", "retriever training",
    "skeet", "shotgun shell", "shotshell", "choke tube", "12 gauge",
}

REGIONS = ["Northeast", "South", "Midwest", "West", "Pacific"]
CHANNELS = ["web", "marketplace", "store", "wholesale"]
CUSTOMER_SEGMENTS = [
    "gift_buyer", "new_parent", "collector", "foodie", "office_gifter",
    "party_planner", "home_decorator", "teacher", "rainy_day_shopper",
]

BRANDS = [
    "Puddle & Co.", "Tiny Beak", "Nestling Goods", "Quack & Carry", "Golden Pond",
    "Mallard Made", "WaddleWorks", "Pondside Pantry", "Ducky Day", "Bright Beak",
]

@dataclass(frozen=True)
class FamilySpec:
    family: str
    category: str
    count_weight: int
    price_range: Tuple[float, float]
    margin_range: Tuple[float, float]
    seasonality: str
    base_units: Tuple[float, float]
    names: Tuple[str, ...]
    descriptors: Tuple[str, ...]
    occasions: Tuple[str, ...]
    materials: Tuple[str, ...]
    audiences: Tuple[str, ...]

FAMILIES: Tuple[FamilySpec, ...] = (
    FamilySpec(
        family="Bath Toys",
        category="Toys & Bath",
        count_weight=60,
        price_range=(5.99, 24.99),
        margin_range=(0.42, 0.64),
        seasonality="summer_bath",
        base_units=(15, 65),
        names=(
            "Classic Yellow Rubber Duck", "Floating Duck Family Bath Set", "Rainbow Duck Bath Squirters",
            "Glow-in-the-Tub Duck", "Mini Duck Bath Parade", "Duck Pond Stacking Cups",
            "Squeaky Duck Trio", "Alphabet Duck Bath Letters", "Duck Bubble Wand Set",
            "Tiny Beak Tub Tossers",
        ),
        descriptors=(
            "cheerful bath-time toy", "soft rounded toddler tub toy", "floating water-play set",
            "bright yellow duck companion", "splash-friendly gift set", "screen-free toddler activity",
        ),
        occasions=("bath time", "baby showers", "toddler birthdays", "summer splash days"),
        materials=("BPA-free vinyl", "soft silicone", "mold-resistant plastic", "recycled bath-safe rubber"),
        audiences=("babies", "toddlers", "new parents", "preschoolers"),
    ),
    FamilySpec(
        family="Baby & Nursery",
        category="Baby",
        count_weight=55,
        price_range=(9.99, 54.99),
        margin_range=(0.35, 0.58),
        seasonality="baby_evergreen",
        base_units=(8, 42),
        names=(
            "Duck Hooded Baby Towel", "Duck Nursery Night Light", "Little Duckling Crib Mobile",
            "Duck Baby Blanket", "Duck Milestone Cards", "Duckling Washcloth Bundle",
            "Duck Baby Shower Gift Set", "Sleepy Duck Sound Machine", "Duck Bib and Burp Cloth Duo",
        ),
        descriptors=(
            "soft nursery essential", "gentle duck-themed baby gift", "cozy bath-to-bedtime accessory",
            "warm neutral nursery accent", "baby shower favorite", "calming bedtime companion",
        ),
        occasions=("baby showers", "newborn gifts", "nursery setup", "first bath"),
        materials=("organic cotton", "bamboo terry", "soft muslin", "warm LED silicone"),
        audiences=("newborns", "new parents", "grandparents", "baby registry shoppers"),
    ),
    FamilySpec(
        family="Plush & Toys",
        category="Toys & Games",
        count_weight=55,
        price_range=(7.99, 49.99),
        margin_range=(0.40, 0.66),
        seasonality="holiday_gift",
        base_units=(7, 38),
        names=(
            "Mallard Plush Pillow", "Tiny Duckling Plush", "Duck Puzzle Board", "Duck Pond Memory Game",
            "Soft Beak Cuddle Duck", "Duck Stacking Ring Toy", "Duck Family Finger Puppets",
            "Goodnight Duck Board Book", "Duck Pull-Along Toy", "Waddle Friends Play Set",
        ),
        descriptors=(
            "soft character toy", "giftable plush friend", "quiet playroom activity",
            "whimsical duck-themed toy", "story-time companion", "playful learning set",
        ),
        occasions=("holiday gifts", "birthday presents", "playroom refresh", "story time"),
        materials=("plush polyester", "painted wood", "thick board book pages", "recycled felt"),
        audiences=("kids", "toddlers", "toy collectors", "teachers"),
    ),
    FamilySpec(
        family="Home Decor",
        category="Home",
        count_weight=50,
        price_range=(8.99, 89.99),
        margin_range=(0.32, 0.55),
        seasonality="decor_q4",
        base_units=(3, 24),
        names=(
            "Ceramic Duck Soap Dish", "Mallard Bathroom Print", "Duck Doorstop", "Golden Duck Bookend Pair",
            "Duck Pond Wall Art", "Tiny Duck Trinket Tray", "Quirky Duck Desk Figurine",
            "Duck-Shaped Planter", "Vintage Pond Duck Vase", "Duck Bathroom Towel Hook",
        ),
        descriptors=(
            "cheerful home accent", "small-space decor piece", "bathroom shelf upgrade",
            "conversation-starting desk accessory", "pond-inspired ceramic piece", "giftable decor item",
        ),
        occasions=("housewarming", "bathroom refresh", "desk styling", "holiday gifting"),
        materials=("ceramic", "brass-finish metal", "watercolor print", "stoneware", "painted resin"),
        audiences=("home decorators", "collectors", "office gifters", "housewarming shoppers"),
    ),
    FamilySpec(
        family="Kitchen & Dining",
        category="Kitchen",
        count_weight=45,
        price_range=(6.99, 69.99),
        margin_range=(0.36, 0.61),
        seasonality="holiday_gift",
        base_units=(5, 32),
        names=(
            "Duck-Shaped Cookie Cutter", "Duck Mug", "Duck Lunch Box", "Duck Measuring Spoon Set",
            "Mallard Tea Towel", "Duck Egg Cup Pair", "Duck Serving Bowl", "Duck Cheese Picks",
            "Duck Kitchen Timer", "Puddle Duck Apron",
        ),
        descriptors=(
            "playful kitchen gift", "small dining accessory", "bright breakfast-table accent",
            "duck-themed kitchen essential", "host gift with a wink", "cheerful countertop item",
        ),
        occasions=("holiday baking", "host gifts", "brunch", "kitchen refresh"),
        materials=("stainless steel", "stoneware", "cotton canvas", "BPA-free plastic", "bamboo"),
        audiences=("home cooks", "gift buyers", "brunch hosts", "families"),
    ),
    FamilySpec(
        family="Apparel",
        category="Clothing & Accessories",
        count_weight=45,
        price_range=(6.99, 79.99),
        margin_range=(0.38, 0.62),
        seasonality="rainy_fall",
        base_units=(5, 30),
        names=(
            "Duck Socks", "Toddler Duck Raincoat", "Duck Graphic Tee", "Mallard Beanie",
            "Duck Pattern Rain Boots", "Puddle Duck Umbrella", "Duckling Pajama Set",
            "Duck Tote Bag", "Tiny Beak Bucket Hat", "Duck Scarf",
        ),
        descriptors=(
            "rainy-day outfit accent", "cozy duck-themed wearable", "playful everyday accessory",
            "giftable clothing item", "bright puddle-friendly favorite", "soft weekend apparel",
        ),
        occasions=("rainy days", "back to school", "casual gifts", "fall outings"),
        materials=("cotton blend", "water-resistant fabric", "soft knit", "canvas", "recycled polyester"),
        audiences=("kids", "parents", "office gifters", "rain lovers"),
    ),
    FamilySpec(
        family="Stationery & Gifts",
        category="Gifts & Stationery",
        count_weight=45,
        price_range=(2.99, 29.99),
        margin_range=(0.48, 0.72),
        seasonality="office_steady",
        base_units=(8, 50),
        names=(
            "Duck Sticker Sheet", "Funny Duck Desk Calendar", "Duck Notebook", "Mallard Memo Pad",
            "Duck Greeting Card Set", "Duck Washi Tape", "Duck Pen Pair", "Duck Desk Notepad",
            "Tiny Duck Gift Tags", "Quack Notes Sticky Pad",
        ),
        descriptors=(
            "small cheerful gift", "office desk brightener", "paper goods with personality",
            "low-cost gift basket add-on", "planner-friendly duck stationery", "school and office accessory",
        ),
        occasions=("office gifts", "teacher gifts", "stocking stuffers", "party favors"),
        materials=("recycled paper", "matte vinyl", "soy-ink cardstock", "smooth gel ink"),
        audiences=("students", "teachers", "office gifters", "stationery fans"),
    ),
    FamilySpec(
        family="Party Supplies",
        category="Party",
        count_weight=35,
        price_range=(4.99, 39.99),
        margin_range=(0.45, 0.68),
        seasonality="summer_party",
        base_units=(6, 45),
        names=(
            "Duck Birthday Banner", "Rubber Duck Party Favor Pack", "Duck Cupcake Toppers",
            "Duck Balloon Set", "Duck Pond Table Runner", "Duck Party Cups", "Duck Confetti Pack",
            "Duck Baby Shower Game Cards", "Duck Treat Bags", "Duck Photo Booth Props",
        ),
        descriptors=(
            "party-ready duck theme", "bright event supply", "baby shower table accent",
            "birthday celebration accessory", "photo-friendly party decor", "easy favor bag filler",
        ),
        occasions=("baby showers", "birthday parties", "pool parties", "classroom parties"),
        materials=("paperboard", "latex-free foil", "recyclable cardstock", "food-safe paper"),
        audiences=("party planners", "parents", "teachers", "gift buyers"),
    ),
    FamilySpec(
        family="Food & Cooking",
        category="Grocery & Gourmet",
        count_weight=35,
        price_range=(4.99, 64.99),
        margin_range=(0.22, 0.46),
        seasonality="food_winter",
        base_units=(4, 28),
        names=(
            "Peking Duck Pancake Dinner Kit", "Hoisin Duck Sauce", "Crispy Duck Spice Rub",
            "Duck Dinner Serving Set", "Peking Night Sauce Trio", "Duck Noodle Broth Base",
            "Duck-Shaped Snack Crackers", "Orange Duck Glaze", "Duck Bao Night Kit",
        ),
        descriptors=(
            "restaurant-inspired dinner kit", "savory pantry item", "weekend cooking project",
            "gourmet duck-night essential", "flavorful sauce for roast duck", "foodie gift pantry pick",
        ),
        occasions=("dinner parties", "holiday meals", "weekend cooking", "foodie gifts"),
        materials=("glass jar", "shelf-stable pantry pack", "spice tin", "boxed meal kit"),
        audiences=("foodies", "home cooks", "dinner hosts", "gourmet gift buyers"),
    ),
    FamilySpec(
        family="Premium Bundles",
        category="Gift Bundles",
        count_weight=35,
        price_range=(29.99, 149.99),
        margin_range=(0.30, 0.56),
        seasonality="holiday_gift",
        base_units=(2, 18),
        names=(
            "Duck Baby Bath Gift Basket", "Duck Spa Basket", "Duck Kitchen Gift Set",
            "Mallard Home Decor Bundle", "Peking Duck Dinner Night Box", "Duck Office Cheer Kit",
            "Rainy Day Duck Apparel Bundle", "Duck Party Starter Box", "Duck Nursery Starter Set",
        ),
        descriptors=(
            "curated gift bundle", "ready-to-wrap duck-themed collection", "higher-value seasonal gift",
            "coordinated semantic shelf bundle", "occasion-ready product set", "premium duck gift assortment",
        ),
        occasions=("holiday gifting", "baby showers", "housewarming", "corporate gifts"),
        materials=("gift box", "assorted materials", "recyclable packaging", "keepsake basket"),
        audiences=("gift buyers", "new parents", "corporate shoppers", "home decorators"),
    ),
    FamilySpec(
        family="Books & Learning",
        category="Books & Education",
        count_weight=25,
        price_range=(5.99, 34.99),
        margin_range=(0.34, 0.58),
        seasonality="school_q3",
        base_units=(4, 26),
        names=(
            "Duck Counting Board Book", "Little Mallard Field Journal", "Duck Pond Coloring Book",
            "Duckling Shapes Flash Cards", "Waddle Along Storybook", "Duck Pond Puzzle Workbook",
            "Duck Science Activity Cards", "Duck Bedtime Story Set",
        ),
        descriptors=(
            "learning-friendly duck book", "screen-free educational activity", "classroom-friendly story item",
            "quiet-time learning gift", "duck-themed early learning tool", "playful reading accessory",
        ),
        occasions=("story time", "classroom gifts", "back to school", "quiet play"),
        materials=("board book pages", "matte paper", "laminated cards", "recycled cardstock"),
        audiences=("teachers", "toddlers", "parents", "early readers"),
    ),
)

SEARCH_EXAMPLES = [
    ("baby_bath", "Baby bath gifts", "cute duck gifts for baby bath time", 0.75),
    ("nursery", "Nursery decor", "duck-themed nursery decor and soft baby room accessories", 0.61),
    ("peking", "Peking duck dinner", "Peking duck dinner products sauce pancake kit and servingware", 0.65),
    ("party", "Rubber duck party", "rubber duck party favors balloons cupcake toppers and shower games", 0.64),
    ("kitchen", "Duck kitchen gifts", "duck kitchen gifts mugs cookie cutters aprons and tea towels", 0.57),
    ("rainy", "Rainy-day apparel", "duck apparel for rainy days socks rain boots umbrellas and raincoats", 0.55),
    ("mallard_decor", "Mallard decor", "mallard home decor ceramic ducks bathroom prints and desk figurines", 0.72),
    ("office", "Office duck gifts", "funny duck office gifts stationery desk calendar notebook and sticky notes", 0.69),
]

DATA_DICTIONARY = [
    ("products", "product_id", "Stable synthetic product identifier"),
    ("products", "sku", "Synthetic SKU"),
    ("products", "product_name", "Duck-themed product display name"),
    ("products", "product_category", "Catalog category"),
    ("products", "product_family", "Curated family used in charts"),
    ("products", "product_description", "Natural-language product description used for embeddings"),
    ("products", "brand", "Synthetic brand"),
    ("products", "price", "List price"),
    ("products", "unit_cost", "Synthetic unit cost"),
    ("products", "margin_rate", "Expected margin rate"),
    ("products", "launch_date", "Synthetic launch date"),
    ("products", "is_active", "Whether product is active"),
    ("products", "seasonality_profile", "Demand pattern used in generation"),
    ("products", "search_text", "Concatenated text embedded by MotherDuck"),
    ("sales_line_items", "order_id", "Synthetic order ID"),
    ("sales_line_items", "line_id", "Synthetic order line ID"),
    ("sales_line_items", "order_date", "Synthetic order date"),
    ("sales_line_items", "product_id", "Product identifier"),
    ("sales_line_items", "quantity", "Units on the order line"),
    ("sales_line_items", "unit_price", "Sale price per unit"),
    ("sales_line_items", "unit_cost", "Unit cost"),
    ("sales_line_items", "revenue", "quantity * unit_price"),
    ("sales_line_items", "cost", "quantity * unit_cost"),
    ("sales_line_items", "margin", "revenue - cost"),
    ("sales_line_items", "region", "Synthetic region"),
    ("sales_line_items", "channel", "Sales channel"),
    ("sales_line_items", "customer_segment", "Synthetic customer segment"),
    ("search_examples", "preset_id", "Stable ID for a preset semantic search"),
    ("search_examples", "label", "Chip label shown in the Dive"),
    ("search_examples", "query_text", "Natural-language query to embed"),
    ("search_examples", "default_threshold", "Suggested similarity threshold"),
]


def month_range(start_month: date, end_month: date) -> List[date]:
    months: List[date] = []
    cur = date(start_month.year, start_month.month, 1)
    end = date(end_month.year, end_month.month, 1)
    while cur <= end:
        months.append(cur)
        if cur.month == 12:
            cur = date(cur.year + 1, 1, 1)
        else:
            cur = date(cur.year, cur.month + 1, 1)
    return months


def days_in_month(month_start: date) -> int:
    if month_start.month == 12:
        nxt = date(month_start.year + 1, 1, 1)
    else:
        nxt = date(month_start.year, month_start.month + 1, 1)
    return (nxt - month_start).days


def seasonality_multiplier(profile: str, month: int) -> float:
    if profile == "summer_bath":
        return {6: 1.65, 7: 1.85, 8: 1.60, 11: 1.20, 12: 1.45}.get(month, 1.0)
    if profile == "baby_evergreen":
        return {3: 1.10, 4: 1.10, 5: 1.12, 11: 1.25, 12: 1.30}.get(month, 1.0)
    if profile == "holiday_gift":
        return {10: 1.15, 11: 1.75, 12: 2.35, 1: 0.80}.get(month, 1.0)
    if profile == "decor_q4":
        return {9: 1.12, 10: 1.25, 11: 1.65, 12: 1.85}.get(month, 0.90)
    if profile == "rainy_fall":
        return {3: 1.20, 4: 1.25, 9: 1.35, 10: 1.55, 11: 1.20}.get(month, 0.90)
    if profile == "summer_party":
        return {4: 1.20, 5: 1.45, 6: 1.75, 7: 1.55, 8: 1.35}.get(month, 0.85)
    if profile == "food_winter":
        return {1: 1.20, 2: 1.10, 11: 1.55, 12: 1.90}.get(month, 0.95)
    if profile == "office_steady":
        return {8: 1.15, 9: 1.20, 11: 1.35, 12: 1.50}.get(month, 1.0)
    if profile == "school_q3":
        return {7: 1.20, 8: 1.60, 9: 1.35, 12: 1.15}.get(month, 0.95)
    return 1.0


def safe_slug(text: str) -> str:
    return "".join(ch if ch.isalnum() else "_" for ch in text.lower()).strip("_")


def weighted_family_counts(total: int) -> Dict[str, int]:
    weights = np.array([f.count_weight for f in FAMILIES], dtype=float)
    raw = weights / weights.sum() * total
    counts = np.floor(raw).astype(int)
    while counts.sum() < total:
        residual = raw - counts
        counts[int(np.argmax(residual))] += 1
    return {spec.family: int(count) for spec, count in zip(FAMILIES, counts)}


def generate_products(total_products: int, seed: int) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    py_rng = random.Random(seed)
    counts = weighted_family_counts(total_products)
    rows = []
    product_num = 1

    for spec in FAMILIES:
        for i in range(counts[spec.family]):
            base_name = py_rng.choice(spec.names)
            variant_bits = []
            if rng.random() < 0.36:
                variant_bits.append(py_rng.choice(["Mini", "Deluxe", "Soft", "Bright", "Cozy", "Giftable", "Premium", "Tiny", "Jumbo"]))
            if rng.random() < 0.30:
                variant_bits.append(py_rng.choice(["2-Pack", "3-Pack", "Bundle", "Set", "Starter Kit", "Family Pack"]))
            if variant_bits:
                name = f"{' '.join(variant_bits)} {base_name}"
            else:
                name = base_name
            # Nudge names to be unique without looking like database sludge.
            if i > 0 and rng.random() < 0.65:
                name = f"{name} - {py_rng.choice(['Sunny Pond', 'Little Waddle', 'Golden Beak', 'Puddle Day', 'Mallard Morning'])}"

            brand = py_rng.choice(BRANDS)
            price = float(np.round(rng.uniform(*spec.price_range), 2))
            margin_rate = float(np.round(rng.uniform(*spec.margin_range), 3))
            unit_cost = float(np.round(price * (1 - margin_rate), 2))
            launch_offset_days = int(rng.integers(0, 760))
            launch_date = date(2023, 1, 1) + timedelta(days=launch_offset_days)
            material = py_rng.choice(spec.materials)
            descriptor = py_rng.choice(spec.descriptors)
            occasion = py_rng.choice(spec.occasions)
            audience = py_rng.choice(spec.audiences)
            style = py_rng.choice([
                "cheerful", "minimal", "whimsical", "warm", "bright", "playful",
                "cozy", "modern", "storybook", "pond-inspired",
            ])
            description = (
                f"A {style} {descriptor} made from {material}. Designed for {audience} and ideal for "
                f"{occasion}. The duck motif is friendly, useful, and gift-ready without wandering into novelty clutter."
            )
            product_id = f"DW{product_num:04d}"
            sku = f"DWT-{safe_slug(spec.family)[:5].upper()}-{product_num:04d}"
            is_active = bool(rng.random() > 0.035)
            popularity = float(np.round(rng.lognormal(mean=0.0, sigma=0.45), 4))
            search_text = (
                f"{name}. Category: {spec.category}. Product family: {spec.family}. "
                f"Description: {description} Brand: {brand}. Intended use: {occasion}. "
                f"Audience: {audience}. Material: {material}."
            )
            rows.append({
                "product_id": product_id,
                "sku": sku,
                "product_name": name,
                "product_category": spec.category,
                "product_family": spec.family,
                "product_description": description,
                "brand": brand,
                "price": price,
                "unit_cost": unit_cost,
                "margin_rate": margin_rate,
                "launch_date": launch_date.isoformat(),
                "is_active": is_active,
                "seasonality_profile": spec.seasonality,
                "base_demand": float(np.round(rng.uniform(*spec.base_units), 3)),
                "popularity_factor": popularity,
                "search_text": search_text,
            })
            product_num += 1

    df = pd.DataFrame(rows)
    validate_no_banned_terms(df)
    return df


def validate_no_banned_terms(products: pd.DataFrame) -> None:
    text = (products["product_name"].fillna("") + " " + products["product_description"].fillna("") + " " + products["search_text"].fillna("")).str.lower()
    hits = []
    for term in sorted(BANNED_TERMS):
        mask = text.str.contains(term, regex=False)
        if mask.any():
            bad = products.loc[mask, ["product_id", "product_name"]].head(10).to_dict("records")
            hits.append((term, bad))
    if hits:
        msg = "Banned hunting/weapon-adjacent terms found:\n" + "\n".join(f"  {term}: {bad}" for term, bad in hits)
        raise ValueError(msg)


def choose_weighted(items: List[str], weights: List[float], rng: np.random.Generator) -> str:
    probs = np.array(weights, dtype=float)
    probs = probs / probs.sum()
    return str(rng.choice(items, p=probs))


def generate_sales(products: pd.DataFrame, start_month: date, end_month: date, seed: int) -> pd.DataFrame:
    rng = np.random.default_rng(seed + 17)
    months = month_range(start_month, end_month)
    rows = []
    order_num = 1
    line_num = 1

    region_weights_by_family = {
        "Food & Cooking": [0.18, 0.22, 0.15, 0.25, 0.20],
        "Baby & Nursery": [0.22, 0.22, 0.20, 0.20, 0.16],
        "Apparel": [0.25, 0.18, 0.22, 0.20, 0.15],
        "Party Supplies": [0.18, 0.28, 0.18, 0.20, 0.16],
    }
    channel_weights_by_family = {
        "Premium Bundles": [0.50, 0.22, 0.12, 0.16],
        "Stationery & Gifts": [0.42, 0.35, 0.18, 0.05],
        "Food & Cooking": [0.36, 0.18, 0.32, 0.14],
        "Party Supplies": [0.38, 0.34, 0.12, 0.16],
    }
    segment_weights_by_family = {
        "Baby & Nursery": [0.25, 0.46, 0.01, 0.01, 0.03, 0.06, 0.03, 0.02, 0.13],
        "Bath Toys": [0.22, 0.42, 0.01, 0.01, 0.02, 0.13, 0.02, 0.04, 0.13],
        "Food & Cooking": [0.18, 0.01, 0.02, 0.60, 0.02, 0.04, 0.04, 0.01, 0.08],
        "Home Decor": [0.20, 0.02, 0.28, 0.02, 0.14, 0.02, 0.26, 0.01, 0.05],
        "Stationery & Gifts": [0.22, 0.02, 0.04, 0.01, 0.32, 0.08, 0.02, 0.24, 0.05],
    }

    for _, p in products.iterrows():
        if not bool(p["is_active"]):
            continue
        launch = datetime.strptime(str(p["launch_date"]), "%Y-%m-%d").date()
        family = str(p["product_family"])
        for month_start in months:
            if launch > (month_start + timedelta(days=days_in_month(month_start) - 1)):
                continue
            seasonal = seasonality_multiplier(str(p["seasonality_profile"]), month_start.month)
            age_months = max(0, (month_start.year - launch.year) * 12 + (month_start.month - launch.month))
            ramp = min(1.0, 0.35 + age_months / 8.0)
            # A small global trend: duck gifts are somehow up. Markets are mysterious and people buy ceramics.
            trend = 1.0 + 0.008 * ((month_start.year - months[0].year) * 12 + (month_start.month - months[0].month))
            expected_units = float(p["base_demand"]) * float(p["popularity_factor"]) * seasonal * ramp * trend
            # Higher priced products move fewer units.
            price_penalty = max(0.45, 1.2 - math.log1p(float(p["price"])) / 4.0)
            expected_units *= price_penalty
            units = int(rng.poisson(max(0.1, expected_units)))
            if units <= 0:
                continue
            remaining = units
            max_lines = max(1, int(math.ceil(units / rng.uniform(1.4, 3.2))))
            for _ in range(max_lines):
                if remaining <= 0:
                    break
                quantity = int(min(remaining, rng.choice([1, 1, 1, 2, 2, 3, 4, 6], p=[.30, .20, .13, .13, .09, .07, .05, .03])))
                remaining -= quantity
                day = int(rng.integers(1, days_in_month(month_start) + 1))
                order_date = date(month_start.year, month_start.month, day)
                discount = float(rng.choice([0, 0, 0, 0.05, 0.10, 0.15], p=[.55, .12, .10, .10, .08, .05]))
                unit_price = float(np.round(float(p["price"]) * (1 - discount), 2))
                unit_cost = float(p["unit_cost"])
                revenue = float(np.round(unit_price * quantity, 2))
                cost = float(np.round(unit_cost * quantity, 2))
                margin = float(np.round(revenue - cost, 2))
                region_weights = region_weights_by_family.get(family, [0.22, 0.22, 0.20, 0.20, 0.16])
                channel_weights = channel_weights_by_family.get(family, [0.44, 0.28, 0.20, 0.08])
                segment_weights = segment_weights_by_family.get(family, [0.25, 0.12, 0.12, 0.08, 0.15, 0.09, 0.11, 0.04, 0.04])
                region = choose_weighted(REGIONS, region_weights, rng)
                channel = choose_weighted(CHANNELS, channel_weights, rng)
                segment = choose_weighted(CUSTOMER_SEGMENTS, segment_weights, rng)
                rows.append({
                    "order_id": f"ORD{order_num:07d}",
                    "line_id": f"LINE{line_num:08d}",
                    "order_date": order_date.isoformat(),
                    "product_id": p["product_id"],
                    "quantity": quantity,
                    "unit_price": unit_price,
                    "unit_cost": unit_cost,
                    "revenue": revenue,
                    "cost": cost,
                    "margin": margin,
                    "region": region,
                    "channel": channel,
                    "customer_segment": segment,
                })
                order_num += 1
                line_num += 1

    return pd.DataFrame(rows)


def write_csv(df: pd.DataFrame, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(path, index=False, quoting=csv.QUOTE_MINIMAL)


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate DuckWorth synthetic data.")
    parser.add_argument("--out-dir", type=Path, default=Path(__file__).resolve().parents[1] / "data")
    parser.add_argument("--products", type=int, default=420)
    parser.add_argument("--start-month", type=str, default="2025-01-01")
    parser.add_argument("--end-month", type=str, default="2026-05-01")
    parser.add_argument("--seed", type=int, default=20260617)
    args = parser.parse_args()

    start_month = datetime.strptime(args.start_month, "%Y-%m-%d").date()
    end_month = datetime.strptime(args.end_month, "%Y-%m-%d").date()
    products = generate_products(args.products, args.seed)
    sales = generate_sales(products, start_month, end_month, args.seed)
    search_examples = pd.DataFrame(SEARCH_EXAMPLES, columns=["preset_id", "label", "query_text", "default_threshold"])
    dictionary = pd.DataFrame(DATA_DICTIONARY, columns=["table_name", "column_name", "description"])

    write_csv(products, args.out_dir / "synthetic_products.csv")
    write_csv(sales, args.out_dir / "synthetic_sales_line_items.csv")
    write_csv(search_examples, args.out_dir / "search_examples.csv")
    write_csv(dictionary, args.out_dir / "data_dictionary.csv")

    summary = pd.DataFrame([
        {"metric": "products", "value": len(products)},
        {"metric": "active_products", "value": int(products["is_active"].sum())},
        {"metric": "sales_line_items", "value": len(sales)},
        {"metric": "sales_revenue", "value": round(float(sales["revenue"].sum()), 2)},
        {"metric": "sales_margin", "value": round(float(sales["margin"].sum()), 2)},
        {"metric": "start_month", "value": start_month.isoformat()},
        {"metric": "end_month", "value": end_month.isoformat()},
        {"metric": "seed", "value": args.seed},
    ])
    write_csv(summary, args.out_dir / "generation_summary.csv")

    print(f"Generated DuckWorth data in {args.out_dir}")
    print(summary.to_string(index=False))
    print("\nProduct families:")
    print(products.groupby("product_family").size().sort_values(ascending=False).to_string())


if __name__ == "__main__":
    main()
