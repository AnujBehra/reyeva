# Rayeva – AI Systems for Sustainable Commerce

## 🎯 Overview

Production-ready AI-powered modules for sustainable e-commerce, built as part of the Rayeva AI Systems Assignment. This project demonstrates structured AI integration with real business logic, focusing on reducing manual catalog effort and improving B2B proposal generation.

### Fully Implemented Modules
- **Module 1**: AI Auto-Category & Tag Generator
- **Module 2**: AI B2B Proposal Generator

### Architecture Outlined
- **Module 3**: AI Impact Reporting Generator
- **Module 4**: AI WhatsApp Support Bot

---

## 🏗️ Architecture Overview

```
reyeva/
├── app/
│   ├── main.py                  # FastAPI application entry point
│   ├── config.py                # Environment-based configuration
│   ├── database.py              # Database setup (SQLAlchemy + SQLite)
│   ├── models/                  # SQLAlchemy ORM models
│   │   ├── product.py           # Product, Category, Tag models
│   │   ├── proposal.py          # B2B Proposal models
│   │   ├── impact.py            # Impact report models (outlined)
│   │   └── conversation.py      # WhatsApp conversation logs (outlined)
│   ├── schemas/                 # Pydantic request/response schemas
│   │   ├── product.py
│   │   ├── proposal.py
│   │   ├── impact.py
│   │   └── conversation.py
│   ├── services/                # Business logic layer
│   │   ├── category_service.py  # Category & tag business logic
│   │   ├── proposal_service.py  # B2B proposal business logic
│   │   ├── impact_service.py    # Impact reporting logic (outlined)
│   │   └── whatsapp_service.py  # WhatsApp bot logic (outlined)
│   ├── ai/                      # AI layer (separated from business logic)
│   │   ├── client.py            # OpenAI client wrapper
│   │   ├── prompts/             # Prompt templates
│   │   │   ├── category.py
│   │   │   └── proposal.py
│   │   └── logger.py            # Prompt + response logging
│   └── routers/                 # API route handlers
│       ├── categories.py
│       ├── proposals.py
│       ├── impact.py
│       └── whatsapp.py
├── tests/                       # Unit & integration tests
│   ├── test_category_service.py
│   ├── test_proposal_service.py
│   └── test_api.py
├── seed_data/                   # Seed data for categories
│   └── categories.json
├── requirements.txt
├── .env.example
└── README.md
```

### Design Principles

1. **Clean Separation of AI and Business Logic**: The `ai/` package handles all LLM interactions (prompt construction, API calls, response parsing). The `services/` package contains pure business logic that validates, transforms, and persists data. Routers are thin HTTP handlers.

2. **Structured JSON Outputs**: All AI responses are validated against Pydantic schemas. OpenAI function calling / JSON mode ensures structured output.

3. **Prompt + Response Logging**: Every AI interaction is logged with timestamp, prompt, response, token usage, and latency to a dedicated `ai_logs` database table.

4. **Environment-based API Key Management**: Configuration uses `pydantic-settings` to load from `.env` files, with validation and defaults per environment.

5. **Error Handling**: Custom exception classes, input validation via Pydantic, graceful AI failure handling with retries.

---

## 🧠 AI Prompt Design

### Module 1: Auto-Category & Tag Generator

**Strategy**: Uses a two-phase prompting approach:
1. **Classification Phase**: The product name + description is sent with the full predefined category list. The LLM classifies using constrained output (JSON mode) to ensure the primary category matches exactly one from the list.
2. **Enrichment Phase**: SEO tags and sustainability filters are generated with explicit instructions for the sustainable commerce domain, including examples of valid filters (plastic-free, compostable, vegan, recycled, etc.).

**Prompt Template** includes:
- System role as a sustainable product catalog expert
- Predefined category list injected dynamically
- Strict JSON schema for output
- Few-shot examples for consistent formatting

### Module 2: B2B Proposal Generator

**Strategy**: Uses chain-of-thought prompting with business constraints:
1. The LLM receives buyer requirements (industry, budget, sustainability goals)
2. It generates a product mix from available catalog data
3. Budget allocation respects the provided limit with explicit constraint in the prompt
4. Impact positioning summary uses sustainability context

**Prompt Template** includes:
- System role as a B2B sustainable procurement advisor
- Available product catalog context
- Budget constraint as a hard rule
- Structured output with cost breakdown schema

---

## 🚀 Getting Started

### Prerequisites
- Python 3.10+
- OpenAI API key

### Installation

```bash
# Clone the repository
git clone <repo-url>
cd reyeva

# Create virtual environment
python -m venv .venv
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env and add your OPENAI_API_KEY

# Run the application
uvicorn app.main:app --reload
```

### API Documentation

Once running, visit:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

### API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/v1/products/categorize` | Auto-categorize a product |
| GET | `/api/v1/products/{id}` | Get product with categories & tags |
| GET | `/api/v1/categories` | List all predefined categories |
| POST | `/api/v1/proposals/generate` | Generate B2B proposal |
| GET | `/api/v1/proposals/{id}` | Get proposal details |
| GET | `/api/v1/ai-logs` | View AI interaction logs |

---

## 📐 Module 3 & 4 – Architecture Outline

### Module 3: AI Impact Reporting Generator

**Architecture**:
- `ImpactReport` model stores: order_id, plastic_saved_kg, carbon_avoided_kg, local_sourcing_score, human_readable_statement
- `impact_service.py` calculates base metrics from order product data (weight, material type, origin)
- AI generates the human-readable impact statement from calculated metrics
- Endpoint: `POST /api/v1/orders/{order_id}/impact-report`

**Estimation Logic**:
- Plastic saved = weight of eco-alternative − estimated plastic equivalent
- Carbon avoided = distance-based estimation using product origin vs. conventional supply chain
- Local sourcing = percentage of products from within 500km radius

### Module 4: AI WhatsApp Support Bot

**Architecture**:
- Webhook endpoint receives WhatsApp messages via Twilio/WhatsApp Business API
- Intent classifier determines: order_status, return_policy, refund_request, general_query
- Order status queries hit the real orders database
- Escalation rules: refund > $100, repeated complaints, explicit escalation request
- `ConversationLog` model stores: session_id, user_message, ai_response, intent, escalated flag
- Endpoint: `POST /api/v1/whatsapp/webhook`

---

## ✅ Running Tests

```bash
pytest tests/ -v
```

---

## 📊 Evaluation Alignment

| Criteria | Implementation |
|----------|---------------|
| **Structured AI Outputs** | Pydantic-validated JSON, OpenAI JSON mode |
| **Business Logic Grounding** | Predefined categories, budget constraints, real data |
| **Clean Architecture** | Separated AI / Services / Routers layers |
| **Practical Usefulness** | Ready for real catalog and B2B workflows |
| **Creativity & Reasoning** | Sustainability-aware prompts, chain-of-thought proposals |
