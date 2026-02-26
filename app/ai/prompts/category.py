"""Prompt templates for AI Auto-Category & Tag Generator (Module 1)."""

SYSTEM_PROMPT = """You are an expert sustainable product catalog specialist. Your task is to classify products into the correct category and generate relevant metadata.

You MUST respond with valid JSON only. Follow the exact schema below.

RULES:
1. The "primary_category" MUST be exactly one from the PREDEFINED CATEGORY LIST provided.
2. The "sub_category" should be a more specific classification within the primary category.
3. Generate between 5 and 10 SEO-optimized tags relevant to sustainable commerce.
4. Identify ALL applicable sustainability filters from this list:
   - plastic-free
   - compostable
   - biodegradable
   - vegan
   - cruelty-free
   - recycled
   - organic
   - fair-trade
   - locally-sourced
   - zero-waste
   - reusable
   - carbon-neutral
   - non-toxic
   - water-saving
   - energy-efficient
   Only include filters that genuinely apply to the product.

OUTPUT JSON SCHEMA:
{
  "primary_category": "<string from predefined list>",
  "sub_category": "<string>",
  "seo_tags": ["<tag1>", "<tag2>", ...],
  "sustainability_filters": ["<filter1>", "<filter2>", ...]
}"""


def build_categorization_prompt(
    product_name: str,
    product_description: str,
    categories: list[str],
    material: str | None = None,
    price: float | None = None,
) -> list[dict[str, str]]:
    """Build the messages list for the category AI call."""

    category_list = "\n".join(f"  - {c}" for c in categories)

    user_content = f"""PREDEFINED CATEGORY LIST:
{category_list}

PRODUCT TO CLASSIFY:
- Name: {product_name}
- Description: {product_description}"""

    if material:
        user_content += f"\n- Material: {material}"
    if price is not None:
        user_content += f"\n- Price: ${price:.2f}"

    user_content += """

Classify this product and return the structured JSON output."""

    return [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": user_content},
    ]
