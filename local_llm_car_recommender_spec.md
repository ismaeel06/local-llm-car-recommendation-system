# Local LLM Car Recommendation App — Spec & Implementation Guide

> Purpose: A single-file reference (for GitHub Copilot or any code generator) that fully specifies a local LLM-based car recommendation web app. The app uses a local LLM for dialogue, a car listings dataset (PakWheels/OLX style), a retrieval/indexing layer for search, and a recommendation engine that turns a conversation profile into ranked car recommendations. This document contains architecture, data schema, detailed installation steps, code structure, prompt recipes, sample code snippets, test plans, and deployment notes.

---

## Table of contents
1. Project overview
2. Goals & success criteria
3. Hardware & software prerequisites
4. High-level architecture
5. Data: schema, ingestion, enrichment
6. Model selection & runtimes (recommended for given hardware)
7. Local LLM integration options and code snippets
8. Backend: API, search, recommendation engine
9. Frontend: Streamlit chat UI (requirements + flows)
10. Prompt engineering & chain logic
11. Example file/folder structure
12. CI / dev workflow
13. Testing, evaluation, and metrics
14. Privacy, ethics & legal considerations
15. Troubleshooting & optimization tips
16. Deliverables for GitHub Copilot (explicit tasks)

---

## 1) Project overview
Build a local-first web app where a user chats with an LLM to express preferences, constraints and priorities about buying a car. After enough conversation, the system performs a retrieval over a local car listings database and returns a ranked set of recommended cars with explanations and links to listings.

**Philosophy**: Use local LLM for what it's good at (structured extraction, natural language generation), and use deterministic logic for what it's bad at (search, ranking, math).

Key features:
- Local LLM (no cloud inference) for privacy and offline capabilities
- Conversation-driven profile extraction (budget, seats, fuel, use-case, region, must-have features)
- **Deterministic SQLite search** with SQL WHERE clauses (no LLM-generated queries)
- **Mathematical scoring** with transparent, debuggable weights (not LLM-based ranking)
- Optional FAISS semantic search for descriptions
- Explainable recommendations with LLM-generated natural language summaries
- Streamlit-based UI for chat + results + query history


## 2) Goals & success criteria
- End-to-end working MVP that runs on a laptop (Core i7-8650U, 16GB RAM, Intel UHD 620)
- Accurate extraction of the conversation profile in ≥85% test cases (simple validation)
- Produce a top-3 recommendation that matches user budget/constraints in ≥80% of synthetic tests
- Clear, human-readable explanations and links to original listings


## 3) Hardware & software prerequisites
**Target hardware**: Core i7-8650U, 16GB RAM, integrated GPU. CPU-only inference expected.

**OS**: Windows 10/11 or Linux (Ubuntu 22.04 recommended)

**Software**:
- Python 3.10 or 3.11
- Git
- Conda or `venv` (virtualenv)
- `pip` packages (listed in `requirements.txt` in this doc)
- One of: `llama.cpp` (gguf models via `llama-cpp-python`) or `Ollama` or a small HF model

**Recommended runtimes**:
- `llama-cpp-python` + GGUF quantized model (3B recommended)
- or `Ollama` with `phi3:mini` (if Ollama supported on OS)


## 4) High-level architecture

```
User Input → Streamlit UI → Backend (embedded)
                              ↓
                         Profile Extractor (LLM)
                              ↓
                         SQL Query Builder (Python)
                              ↓
                         SQLite Search
                              ↓
                         Deterministic Scorer (Math)
                              ↓
                         Explanation Generator (LLM)
                              ↓
                         Results Display
```

**Components**:
- **Frontend (Streamlit)**: chat UI with text input, message streaming, recommendation display, and query history.
- **Backend (embedded in Streamlit)**: manages conversation state, calls the LLM, performs retrieval and ranking. No separate API server needed.
- **Local LLM runtime**: `llama.cpp` via `llama-cpp-python` or `Ollama` CLI.
  - **Used for**: Profile extraction (JSON), natural language explanations
  - **NOT used for**: Search query generation (we use Python), ranking (we use math)
- **Dataset & search**:
  - SQLite storing normalized car records (indexed by make, model, year, price, city)
  - Optional: FAISS vector store for semantic retrieval from descriptions
- **Recommendation Engine**: Pure Python scoring function with transparent weights (price_fit, age_score, km_score, fuel_match, feature_match)


## 5) Data: schema, ingestion, enrichment

### 5.1 Core dataset schema (SQLite / CSV)
Use these columns — they map to your earlier list and the app requirements:

| Column | Type | Description |
|---|---:|---|
| ad_id | TEXT / PRIMARY KEY | Unique listing id |
| car_name | TEXT | Full listing title |
| make | TEXT | Manufacturer |
| model | TEXT | Model name |
| year | INTEGER | Year of manufacture |
| kms_driven | INTEGER | Odometer reading |
| price | FLOAT | Asking price (local currency) |
| fuel_type | TEXT | Petrol/Diesel/Hybrid/EV |
| registration_city | TEXT | City |
| car_documents | TEXT | "all papers", "no papers", etc. |
| assembly | TEXT | Local / Imported |
| transmission | TEXT | Manual/Automatic |
| condition | TEXT | Excellent / Good / Fair / Damaged |
| seller_location | TEXT | City / area |
| description | TEXT | Unstructured ad description |
| features | TEXT | comma-separated features (sunroof, ABS...) |
| image_urls | TEXT | JSON array or pipe-separated |
| profile_json | TEXT | JSON blob of extracted fields |

### 5.2 Enrichment fields (optional)
- safety_rating (float), boot_capacity (int liters), seating (int), fuel_economy (km_per_liter), reliability_score (0-10), maintenance_cost_est (annual in local currency), region_availability (list)

These can be obtained from spec pages (PakWheels compare, CarQuery API) or approximated.

### 5.3 Ingestion pipeline
1. Raw CSV/JSON listings → cleaning script `scripts/ingest.py`:
   - normalize make/model casing
   - parse price numbers (strip currency symbols)
   - parse KM numbers
   - extract features via regex / simple NER
   - compute `age` = current_year - year
   - store cleaned rows into `db/cars.sqlite`

2. Optional enrichment step `scripts/enrich.py`:
   - For unique (make, model, year) pairs call external spec APIs or scraped spec dumps
   - Merge in safety_rating, seating, boot_capacity, fuel_economy

3. Build indexes:
   - SQL indices on `price`, `make`, `model`, `year`, `registration_city`
   - Build FAISS vector store on `description` or `features` embeddings via `sentence-transformers`


## 6) Model selection & runtimes

**Why Local LLM vs OpenAI/Azure?**

| Aspect | Local LLM (Our Approach) | OpenAI + Azure Search |
|--------|-------------------------|----------------------|
| **Cost** | Free (one-time setup) | $0.002/request + Azure fees |
| **Privacy** | 100% local | Data sent to cloud |
| **Offline** | Works without internet | Requires connection |
| **Speed** | 2-5 sec (CPU) | 1 sec (network) |
| **Quality** | Good for structured tasks | Excellent for complex NLP |
| **Control** | Full customization | Vendor lock-in |
| **Dataset size** | <10K cars (SQLite) | 100K+ cars (Azure Search shines) |

**Verdict**: For Pakistani car recommendations on a laptop with privacy requirements and small dataset, local LLM wins.

**Given hardware constraints (16GB RAM, CPU-only)** — pick one of these:

- **phi3:mini** (via Ollama) — recommended if you can install Ollama on your OS. Small, fast, excellent for chat.
- **Llama 3.1 8B** — *not recommended* for this hardware (8B will be slow and memory-hungry) unless heavily quantized and using swap.
- **Mistral 7B (Q4 quant)** — possible but slow.
- **Small GGUF model 3B** (e.g., Llama 3 small variant or community 3B) — recommended with `llama.cpp`.

**Runtimes**:
- `llama-cpp-python` (wraps `llama.cpp`) — lightweight and runs on CPU with GGUF models.
- `Ollama` — convenient model management + easy CLI; can call via subprocess.


## 7) Local LLM integration options & code snippets

Three suggested integration patterns:

### 7.1 Using `llama-cpp-python` (LangChain `LlamaCpp`)
**Install**:
```bash
pip install llama-cpp-python langchain
```

**Load model**:
```py
from langchain.llms import LlamaCpp
llm = LlamaCpp(model_path="models/my_model.gguf", n_ctx=2048, temperature=0.7, max_tokens=512)
```

**Notes**: choose `max_tokens` smaller on CPU, keep `n_ctx` within model limits.

### 7.2 Using Ollama via subprocess (quick wrapper)
**Install** Ollama per platform. Pull `phi3:mini`:
```bash
ollama pull phi3:mini
```

**Python wrapper** (very simple):
```py
import subprocess
class OllamaClient:
    def __init__(self, model="phi3:mini"):
        self.model = model
    def generate(self, prompt: str) -> str:
        p = subprocess.run(["ollama","run",self.model,"--quiet"], input=prompt.encode(), stdout=subprocess.PIPE)
        return p.stdout.decode("utf-8")
```

Wrap this for LangChain or call directly in the app flow.

### 7.3 Using `transformers` / HuggingFace pipeline (small models)
**Install**:
```bash
pip install transformers accelerate
```

**Load & wrap**:
```py
from transformers import AutoModelForCausalLM, AutoTokenizer, pipeline
from langchain.llms import HuggingFacePipeline

tokenizer = AutoTokenizer.from_pretrained("gpt2")
model = AutoModelForCausalLM.from_pretrained("gpt2")
pipe = pipeline("text-generation", model=model, tokenizer=tokenizer, max_new_tokens=256)
llm = HuggingFacePipeline(pipeline=pipe)
```

Note: replace `gpt2` with a small local gguf-compatible model available for CPU. Large HF models will not fit.


## 8) Backend: API, search, recommendation engine

### 8.1 Conversation profile extraction
Maintain a `conversation_profile` JSON object with these fields:
```json
{
  "budget_min": null,
  "budget_max": null,
  "use_case": null,
  "fuel_preference": null,
  "seats": null,
  "parking_constraint": null,
  "mileage_priority": null,
  "brand_pref": [],
  "must_have": [],
  "region": null
}
```

Extraction approach:
- After each user message, send the message + current profile to the LLM with a small structured-extraction prompt. Ask the LLM to return the updated profile as JSON only.
- Validate/normalize numeric fields (budget strings -> numbers, seat strings -> ints).

**Example extraction prompt**:
```
You are a JSON extractor. Given the user's message and the current profile, update and return only the JSON of the profile with keys: budget_min, budget_max, use_case, fuel_preference, seats, parking_constraint, mileage_priority, brand_pref, must_have, region.
User message: "I want a family car under 3 million PKR, prefer hybrid, seats 5"
Current profile: {....}

Return the updated profile JSON only.
```

### 8.2 Search / retrieval

**Primary approach: Deterministic SQL (no LLM)**
- Translate profile dict directly to SQL WHERE clauses in Python
- Example: `{"budget_max": 2000000, "fuel_preference": "Petrol"}` → `SELECT * FROM cars WHERE price <= 2000000 AND fuel_type = 'Petrol'`
- Fast, debuggable, testable, no LLM hallucinations

**Optional: FAISS semantic search**
- Use `sentence-transformers` to embed car descriptions
- Query with user's free-text preferences for semantic matching
- Combine with SQL results for hybrid retrieval

**Why not Azure/Lucene?**
- Azure Cognitive Search requires cloud infrastructure and costs money
- LLM-generated Lucene queries are brittle (syntax errors, hallucinations)
- SQLite + Python is sufficient for <10K cars

Return the top `N` candidate listings (e.g., top 10) to the recommendation engine.

### 8.3 Recommendation / scoring
Compute per-car score from normalized components (0..1):
- `price_fit` — how much price fits into budget range
- `age_score` — newer cars score higher
- `km_score` — lower mileage scores higher
- `fuel_fit` — exact fuel preference match
- `feature_match` — fraction of must-have features present
- `reliability` — if available

Weighted sum example:
```py
def score_car(car, profile, weights=None):
    if weights is None:
        weights = {"price":0.35, "fuel":0.15, "features":0.2, "reliability":0.15, "age_kms":0.15}
    # compute normalized measures then sum
    return weighted_sum
```

Return top-3 with explanation strings (generated by LLM or assembled from template).


## 9) Frontend: Streamlit chat UI

Key UI elements:
- Chat box (user input) with streaming model reply
- Recommend button (optional) — call recommendation pipeline when user asks or when sufficient profile fields present
- Results panel: top-3 cards with image, price, kms, seller location, pros/cons, link to listing
- Query history expander (store last N prompts)

**Streamlit tips**:
- Use `st.session_state` to store `conversation_profile` and `messages`.
- Use `st.cache_resource` to cache LLM client & DB connection so model doesn't reload on every change.


## 10) Prompt engineering & chain logic

**Three LLM-powered steps** (keep LLM usage minimal and focused):

1. **Profile Extraction** (after each user message):
   - Prompt: "Extract structured preferences from user message and update profile JSON"
   - Input: user message + current profile dict
   - Output: updated profile JSON
   - Temperature: 0.3 (low, we want consistency)
   - Few-shot: 2-3 examples of message → profile updates

2. **Explanation Generation** (after scoring):
   - Prompt: "Generate natural language explanation for why each car matches user preferences"
   - Input: top-3 cars JSON + user profile
   - Output: bullet points with pros/cons per car
   - Temperature: 0.7 (higher for natural variety)

3. **Conversational Response** (chat mode):
   - Prompt: "You are a helpful car buying assistant. Answer user questions about their preferences."
   - Input: conversation history + current message
   - Output: friendly response
   - Temperature: 0.8

**What LLM does NOT do**:
- ❌ Generate SQL queries (we use Python string building)
- ❌ Rank/score cars (we use deterministic math)
- ❌ Filter search results (SQL handles this)

**Few-shot examples**: Include in prompts to improve reliability, especially for JSON extraction.


## 11) Example file / folder structure
```
car-recommender/
├─ README.md
├─ requirements.txt
├─ models/
│  └─ my_model.gguf
├─ app.py            # Streamlit app (or ./frontend/app.py)
├─ backend/
│  ├─ server.py      # optional FastAPI server
│  ├─ llm_client.py  # abstraction over LlamaCpp/Ollama/HF
│  └─ recommender.py # scoring + retrieval orchestration
├─ data/
│  ├─ raw_listings.csv
│  ├─ cleaned_listings.csv
│  └─ cars.sqlite
├─ scripts/
│  ├─ ingest.py
│  ├─ enrich.py
│  └─ build_faiss.py
├─ notebooks/
│  └─ EDA.ipynb
└─ tests/
   ├─ test_scoring.py
   └─ test_extraction.py
```


## 12) CI / dev workflow
- `pre-commit` for formatting (`black` / `ruff`) and linting
- `pytest` for unit tests
- GitHub Actions to run tests on push (no model downloads in CI)


## 13) Testing, evaluation & metrics
- Unit test `score_car` with contrived inputs
- Integration test that runs a short chat and verifies a JSON profile
- Human evaluation: recruit at least 5 users to rate top-3 recommendations (relevance 1–5)
- Offline evaluation: build synthetic profiles with known best model and compute top-1/top-3 match rate


## 14) Privacy, ethics & legal considerations
- Do not store personal contact information (seller phone numbers) unless explicit permission
- Respect websites' Terms of Service when scraping (adhere to `robots.txt`)
- Show disclaimers: "This is a recommendation tool, verify details with seller"


## 15) Troubleshooting & optimization tips
- If model fails to load: reduce `n_ctx`, lower `max_tokens`, or try a smaller model
- If CPU usage is high: accept slower responses, profile with `top`/Task Manager
- Use `st.cache_resource` to persist model/DB connections in Streamlit
- Use swapfile if absolutely necessary (SSD wear risk) — prefer smaller model instead


## 16) Deliverables for GitHub Copilot (explicit tasks)
Use the following checklist to instruct Copilot (or any code-gen) in sequential PR-sized tasks.

**Task 1 — Project scaffold**
- Create repo structure above, `requirements.txt`, and a `README.md` (this file)
- Add `.gitignore` (Python, venv, models)

**Task 2 — Data ingestion**
- Implement `scripts/ingest.py` to normalize CSV -> `cars.sqlite`
- Implement `scripts/enrich.py` (stubbed with clear TODOs to call spec APIs)

**Task 3 — Local LLM client**
- Add `backend/llm_client.py` with class `LlamaClient` and `OllamaClient` and clear factory `get_llm_client()` that reads `LLM_BACKEND` env var.
- Implement test double for offline tests (returns canned responses)

**Task 4 — Recommender**
- Implement `backend/recommender.py` with `extract_profile(message, profile)`, `search_candidates(profile, top_k)`, `score_candidates(candidates, profile)`, `format_results(candidates, profile)`.

**Task 5 — Frontend**
- Implement `app.py` (Streamlit) with chat interface, use `st.session_state` to store messages and profile, and UI to display top-3 cards.

**Task 6 — Integration tests**
- Add tests under `tests/` with sample CSV fixtures and unit tests for scoring and extraction.

**Task 7 — Documentation**
- Add developer docs for how to download models, convert to GGUF if needed, and how to run the app locally.

---

### Requirements.txt (suggested)
```
streamlit
langchain
llama-cpp-python
sqlalchemy
pandas
numpy
faiss-cpu
sentence-transformers
transformers
uvicorn
fastapi
python-dotenv
pytest
requests
```


---

## Final notes
- This spec aims to be prescriptive enough that GitHub Copilot can generate code for each file. Feed Copilot individual tasks from section **16)** rather than asking for the entire app in a single prompt — smaller PR-sized asks produce much better, testable code.
- If you want, I can now produce the **exact** `app.py` (Streamlit), `backend/llm_client.py`, and `backend/recommender.py` files as ready-to-run Python scripts targeted to your laptop (using `llama-cpp-python` and a 3B GGUF model). Say **"Yes — generate the code files"** and I’ll create them.

---

*End of spec.*

