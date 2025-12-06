# Local LLM Car Recommendation System

A privacy-first, offline-capable car recommendation system that uses local LLM for conversational preference extraction and deterministic scoring for car matching.

## 🎯 Features

- **100% Local & Private**: No data sent to cloud, works completely offline
- **Conversational Interface**: Chat naturally about your car preferences
- **Smart Extraction**: LLM extracts structured preferences from conversation
- **Deterministic Scoring**: Transparent, mathematical ranking (not black-box AI)
- **Pakistani Market**: Designed for OLX/PakWheels style listings
- **Lightweight**: Runs on laptop CPU (Core i7-8650U, 16GB RAM)

## 🏗️ Architecture

```
User Chat → Profile Extractor (LLM) → SQL Search (Python) → Scorer (Math) → Explainer (LLM) → Results
```

**What LLM does**: Profile extraction (JSON), natural language explanations  
**What LLM doesn't do**: Search queries (we use Python), ranking (we use math)

## 📋 Prerequisites

- Python 3.10 or 3.11
- 16GB RAM (minimum)
- Windows 10/11 or Linux (Ubuntu 22.04+)
- One of:
  - `llama-cpp-python` + GGUF model (recommended)
  - Ollama with `phi3:mini`

## 🚀 Quick Start

### 1. Clone and Setup

```bash
cd locallm_car_recommendation_system
python -m venv venv
venv\Scripts\activate  # On Windows
# source venv/bin/activate  # On Linux/Mac
pip install -r requirements.txt
```

### 2. Download a Model

**Option A: Using Ollama (easiest)**
```bash
# Install Ollama from https://ollama.ai
ollama pull phi3:mini
```

**Option B: Using llama-cpp-python**
```bash
# Download a 3B GGUF model (e.g., Phi-3-mini)
# Place it in models/ directory
# Example: models/phi-3-mini-4k-instruct-q4.gguf
```

### 3. Prepare Data

```bash
# Ingest the OLX dataset into SQLite
python scripts/ingest.py
```

### 4. Run the App

```bash
streamlit run app.py
```

Visit `http://localhost:8501` in your browser.

## 📁 Project Structure

```
car-recommender/
├── app.py                 # Streamlit UI
├── backend/
│   ├── llm_client.py      # LLM abstraction (Ollama/llama.cpp)
│   └── recommender.py     # Profile extraction, search, scoring
├── scripts/
│   ├── ingest.py          # CSV → SQLite ingestion
│   └── enrich.py          # Optional: add enrichment data
├── data/
│   ├── OLX_cars_dataset00.csv  # Raw data
│   └── cars.sqlite             # Processed database
├── models/                # Place GGUF models here
├── tests/                 # Unit tests
└── notebooks/             # Exploratory analysis
```

## 🔧 Configuration

Create a `.env` file (optional):

```env
# LLM Backend (ollama or llamacpp)
LLM_BACKEND=ollama

# Model configuration
MODEL_NAME=phi3:mini
MODEL_PATH=models/phi-3-mini-4k-instruct-q4.gguf

# LLM parameters
MAX_TOKENS=512
TEMPERATURE=0.7
```

## 🧪 Testing

```bash
pytest tests/
```

## 📊 How It Works

### 1. Conversation Profile Extraction
User: *"I need a family car under 2 million, prefer automatic"*  
→ LLM extracts: `{"budget_max": 2000000, "transmission": "Automatic", "use_case": "family"}`

### 2. SQL Search (Deterministic)
Profile → Python builds SQL:  
`SELECT * FROM cars WHERE price <= 2000000 AND transmission = 'Automatic'`

### 3. Scoring (Mathematical)
Each car gets scored on:
- **Price fit** (35%): How well it fits budget
- **Age score** (15%): Newer is better
- **Mileage score** (15%): Lower KMs is better
- **Fuel match** (15%): Matches preference
- **Feature match** (20%): Has must-have features

### 4. Explanation (LLM)
Top 3 cars → LLM generates natural language pros/cons

## 🆚 Why Not OpenAI/Azure?

| Aspect | This App | OpenAI + Azure |
|--------|----------|----------------|
| Cost | Free | $$$ per request |
| Privacy | 100% local | Cloud-based |
| Offline | ✅ Works | ❌ Requires internet |
| Speed | 2-5 sec | 1 sec |
| Dataset | <10K cars | 100K+ cars |

For small datasets and privacy-sensitive use cases (car buying), local LLM is superior.

## 🎓 Learning Resources

- Spec document: `local_llm_car_recommender_spec.md`
- Model selection guide: See spec section 6
- Prompt engineering: See spec section 10

## 🤝 Contributing

1. Add tests for new features
2. Follow Black code style
3. Update docs

## 📝 License

MIT License - See LICENSE file

## 🙏 Acknowledgments

- Dataset: OLX Pakistan car listings
- LLM: Phi-3-mini / Llama.cpp community
- Inspired by conversational recommendation systems

---

**Note**: This is an educational/demo project. Always verify car details with sellers before purchase.
