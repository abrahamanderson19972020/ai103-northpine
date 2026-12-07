"""Module 05: turn the catalog into small text files, one per product.
A search index likes small documents with one topic each.
Run it from the starter-kit folder:
python labs/m05_make_docs.py
"""

import json, shutil, os
from pathlib import Path

out = Path("data/search-docs")
out.mkdir(exist_ok=True)

# 1. One Markdown file per product.
with open("data/products.json", encoding="utf-8") as file:
    products = json.load(file)
for product in products:
    specs = ", ".join(f"{name}: {value}" for name, value in product["specs"].items())
    text = (
        f"# {product['name']}\n\n"
        f"SKU: {product['sku']}. Brand: {product['brand']}. Category_ {product['category']}. \n"
        f"Season: {product['season']}. Weight: {product['weight_g']} g. Price: {product['price_nok']} NOK. \n"
        f"Warranty: {product['warranty_years']} years. \n \n"
        f"{product['description']}\n\n"
        f"Specs: {specs}\n"
    )
    (out /f"product- {product['sku']}.md").write_text(text, encoding="utf-8")

# 2. Copy the manuals and the returns policy next to them
for pdf in list(Path("data/manuals").glob("*.pdf")) + [Path("data/policies/returns-policy.pdf")]:
    shutil.copy(pdf, out / pdf.name)

print(len(list(out.iterdir())), "files are ready in", out)