"""Module 04: an answer in a fixed format (structured output).
Run it from the starter-kit folder:
python labs/m04_json.py
"""
import json
import os
from azure.ai.projects import AIProjectClient
from azure.identity import DefaultAzureCredential
from dotenv import load_dotenv
from pydantic import BaseModel, ValidationError

load_dotenv()
project = AIProjectClient(endpoint=os.environ["AZURE_AI_PROJECT_ENDPOINT"],
                          credential=DefaultAzureCredential())
client = project.get_openai_client()
deployment = os.environ["MODEL_DEPLOYMENT_NAME"]

# 1. The format we want back. Every answer must have exactly these four fields.
class GearAdvice(BaseModel):
    answer:str          # one or two sentences for the customer
    skus: list[str]     # product codes from our list
    season: str         # represents the season
    needs_staff: bool   # True if a human should take over


# 2. A few real products from the shop, so the model can only pick from these.
with open("data/products.json", encoding="utf-8") as file:
    products = [product for product in json.load(file) if product["category"] in ("Tents", "Sleeping bags")]
    product_list = "\n".join(f'{product["sku"]}: {product["name"]}, {product["season"]},{product["price_nok"]} NOK' for product in products)

# 3. Ask, and tell the SDK which format we expect.
try:
    response = client.responses.parse(
    model=deployment,
    instructions="You are the Gear Guide of Northpine Outfitters. Recommend only products from this list:\n" + product_list,
    input="We are two people and want to camp in the mountains in February. What do we need to sleep warm?",
    text_format=GearAdvice,
    max_output_tokens=2000)
except ValidationError:
    raise SystemExit("The answer does not match the format. It was probably cut off. Raise max_output_tokens.")


# 4.  No text to search through. We get an object with fields.
advice = response.output_parsed
if advice is None:
    raise SystemExit(
        f"No answer came back. Status: {response.status}. "
        "The model used all its tokens for thinking. Raise max_output_tokens "
    )
print("Answer:    ", advice.answer)
print("SKUs: ", advice.skus)
print("Season: ", advice.season)
print("Needs staff:", advice.needs_staff)
print("---")
print("Raw JSON: ", response.output_text)
