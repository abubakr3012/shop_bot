import json
import re

import requests

from config import AI_PROVIDER, GEMINI_API_KEY, GEMINI_MODEL, GROQ_API_KEY, GROQ_MODEL


MAX_PRODUCTS_FOR_AI = 60


def find_products_with_ai(query, products):
    provider = AI_PROVIDER.lower()
    if provider == "groq" and GROQ_API_KEY:
        return ask_groq(query, products)
    if provider == "gemini" and GEMINI_API_KEY:
        return ask_gemini(query, products)
    return []


def ask_groq(query, products):
    response = requests.post(
        "https://api.groq.com/openai/v1/chat/completions",
        headers={
            "Authorization": f"Bearer {GROQ_API_KEY}",
            "Content-Type": "application/json",
        },
        json={
            "model": GROQ_MODEL,
            "messages": [
                {"role": "system", "content": system_prompt()},
                {"role": "user", "content": user_prompt(query, products)},
            ],
            "temperature": 0.1,
            "max_tokens": 300,
        },
        timeout=12,
    )
    response.raise_for_status()
    content = response.json()["choices"][0]["message"]["content"]
    return parse_ids(content)


def ask_gemini(query, products):
    response = requests.post(
        f"https://generativelanguage.googleapis.com/v1beta/models/{GEMINI_MODEL}:generateContent",
        headers={
            "x-goog-api-key": GEMINI_API_KEY,
            "Content-Type": "application/json",
        },
        json={
            "contents": [
                {
                    "parts": [
                        {"text": f"{system_prompt()}\n\n{user_prompt(query, products)}"}
                    ]
                }
            ],
            "generationConfig": {"temperature": 0.1, "maxOutputTokens": 300},
        },
        timeout=12,
    )
    response.raise_for_status()
    parts = response.json()["candidates"][0]["content"]["parts"]
    content = "\n".join(part.get("text", "") for part in parts)
    return parse_ids(content)


def system_prompt():
    return (
        "You are a product search assistant for a Telegram shop. "
        "Return only JSON. Select product ids that match the user's request. "
        "Use product name, description, category, price, and stock. "
        "If nothing matches, return {\"ids\": []}."
    )


def user_prompt(query, products):
    short_products = []
    for product in products[:MAX_PRODUCTS_FOR_AI]:
        short_products.append(
            {
                "id": product["id"],
                "name": product["name"],
                "description": product["description"],
                "category": product["category"],
                "price": product["price"],
                "stock": product["stock"],
            }
        )
    return json.dumps(
        {
            "query": query,
            "products": short_products,
            "answer_format": {"ids": [1, 2, 3]},
        },
        ensure_ascii=False,
    )


def parse_ids(content):
    try:
        data = json.loads(extract_json(content))
        ids = data.get("ids", [])
        return [int(product_id) for product_id in ids if str(product_id).isdigit()]
    except (TypeError, ValueError, json.JSONDecodeError):
        return []


def extract_json(content):
    match = re.search(r"\{.*\}", content, flags=re.DOTALL)
    return match.group(0) if match else content
