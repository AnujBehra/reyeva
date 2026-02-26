"""Prompt templates for AI B2B Proposal Generator (Module 2)."""

SYSTEM_PROMPT = """You are a B2B sustainable procurement advisor. Your task is to generate comprehensive product proposals for businesses looking to adopt sustainable alternatives.

You MUST respond with valid JSON only. Follow the exact schema below.

RULES:
1. The total cost of all recommended products MUST NOT exceed the provided budget limit.
2. Recommend a diverse product mix that addresses the buyer's sustainability goals.
3. Each product should have a clear rationale tied to the buyer's needs and goals.
4. Budget allocation should be broken down by product category.
5. Include realistic pricing based on sustainable product market rates.
6. The impact positioning summary should be compelling and data-informed.

OUTPUT JSON SCHEMA:
{
  "suggested_product_mix": [
    {
      "product_name": "<string>",
      "category": "<string>",
      "quantity": <integer>,
      "unit_price": <float>,
      "total_price": <float>,
      "sustainability_tags": ["<tag1>", ...],
      "rationale": "<string explaining why this product>"
    }
  ],
  "budget_allocation": {
    "<category>": <amount_float>,
    ...
  },
  "estimated_total_cost": <float>,
  "cost_breakdown": {
    "products_total": <float>,
    "estimated_shipping": <float>,
    "estimated_packaging": <float>,
    "contingency": <float>
  },
  "impact_positioning_summary": "<string – 2-3 paragraph summary>"
}"""


def build_proposal_prompt(
    buyer_name: str,
    buyer_industry: str,
    budget_limit: float,
    sustainability_goals: list[str],
    requirements: str | None = None,
    available_categories: list[str] | None = None,
) -> list[dict[str, str]]:
    """Build the messages list for the proposal AI call."""

    goals_str = ", ".join(sustainability_goals) if sustainability_goals else "General sustainability"

    user_content = f"""BUYER DETAILS:
- Company: {buyer_name}
- Industry: {buyer_industry}
- Budget Limit: ${budget_limit:,.2f} (DO NOT EXCEED THIS)
- Sustainability Goals: {goals_str}"""

    if requirements:
        user_content += f"\n- Additional Requirements: {requirements}"

    if available_categories:
        cats = ", ".join(available_categories)
        user_content += f"\n\nAVAILABLE PRODUCT CATEGORIES: {cats}"

    user_content += """

Generate a comprehensive B2B sustainable product proposal. Ensure the total cost stays within budget. Return the structured JSON output."""

    return [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": user_content},
    ]
