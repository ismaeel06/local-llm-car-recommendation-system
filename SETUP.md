# Setup Guide - Car Recommendation System

## 🚀 Quick Start (5 minutes)

### Step 1: Install Dependencies

```bash
# Create virtual environment (recommended)
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# Install packages
pip install -r requirements.txt
```

### Step 2: Choose Your LLM Backend

You have two main options:

#### Option A: Ollama (Easiest - Recommended)

1. **Install Ollama**
   - Windows: Download from https://ollama.ai
   - Linux: `curl -fsSL https://ollama.ai/install.sh | sh`
   - Mac: `brew install ollama`

2. **Pull a model**
   ```bash
   ollama pull phi3:mini
   ```

3. **Create `.env` file**
   ```env
   LLM_BACKEND=ollama
   MODEL_NAME=phi3:mini
   ```

#### Option B: llama-cpp-python (More Control)

1. **Download a GGUF model**
   
   Recommended: Phi-3-mini (3.8B parameters, Q4 quantization)
   
   Sources:
   - HuggingFace: https://huggingface.co/models?search=gguf+phi-3
   - TheBloke's collection: https://huggingface.co/TheBloke
   
   Example: `phi-3-mini-4k-instruct-q4_K_M.gguf` (~2.3GB)

2. **Place model in `models/` directory**
   ```
   models/
   └── phi-3-mini-4k-instruct-q4_K_M.gguf
   ```

3. **Create `.env` file**
   ```env
   LLM_BACKEND=llamacpp
   MODEL_PATH=models/phi-3-mini-4k-instruct-q4_K_M.gguf
   N_CTX=2048
   ```

### Step 3: Prepare Database

```bash
# Ingest the OLX dataset into SQLite
python scripts/ingest.py
```

You should see:
```
✅ Successfully ingested 9179 records into data/cars.sqlite
```

### Step 4: Run the App

```bash
streamlit run app.py
```

The app will open in your browser at `http://localhost:8501`

---

## 🧪 Testing the App

### Option 1: Use Mock LLM (No model needed)

For quick testing without downloading models:

```env
LLM_BACKEND=mock
```

The mock LLM returns canned responses - perfect for UI testing.

### Option 2: Test Individual Components

```bash
# Test LLM client
python backend/llm_client.py

# Test recommendation engine
python backend/recommender.py

# Run unit tests
python -m pytest tests/ -v
```

---

## 📊 Dataset Information

- **Source**: OLX Pakistan car listings
- **Records**: 9,179 cars
- **Price Range**: 185K - 5M PKR
- **Years**: 1989 - 2024
- **Top Brands**: Suzuki (3,048), Honda (1,758), Toyota (1,606)

---

## 💬 Example Conversations

### Example 1: Family Car
```
You: I need a family car with automatic transmission
Bot: [Updates profile] What's your budget range?
You: Around 2 million PKR
Bot: [Shows recommendations]
```

### Example 2: Budget Car
```
You: Show me cheap cars under 500k
Bot: [Shows budget options]
```

### Example 3: Specific Requirements
```
You: I want a Toyota Corolla, 2015 or newer, automatic, under 2.5M
Bot: [Filters and shows matches]
```

---

## ⚙️ Configuration

### `.env` File Options

```env
# LLM Backend
LLM_BACKEND=ollama          # ollama, llamacpp, or mock
MODEL_NAME=phi3:mini        # For Ollama
MODEL_PATH=models/...       # For llama-cpp-python

# Generation Parameters
MAX_TOKENS=512              # Max response length
TEMPERATURE=0.7             # Creativity (0-1)
N_CTX=2048                  # Context window size

# Database
DATABASE_PATH=data/cars.sqlite

# Debug
DEBUG=false
```

---

## 🔧 Troubleshooting

### Issue: "Model not found"

**Ollama:**
```bash
ollama list  # Check installed models
ollama pull phi3:mini  # Install model
```

**llama-cpp-python:**
- Verify model file exists in `models/` directory
- Check file path in `.env` matches actual filename

### Issue: "Database not found"

Run the ingestion script:
```bash
python scripts/ingest.py
```

### Issue: "Slow responses"

1. Use smaller model (phi3:mini instead of larger models)
2. Reduce `MAX_TOKENS` in `.env`
3. Lower `N_CTX` (context window)
4. Close other applications to free RAM

### Issue: "Out of memory"

1. Use more aggressive quantization (Q4 instead of Q6)
2. Try Phi-3-mini (3.8B) instead of larger models
3. Close browser tabs and other apps
4. Consider using mock LLM for UI testing

### Issue: Import errors

```bash
pip install --upgrade -r requirements.txt
```

---

## 📈 Performance Expectations

On Core i7-8650U, 16GB RAM:

- **Model Loading**: 10-30 seconds (first time only)
- **Response Time**: 2-5 seconds per message
- **Memory Usage**: 3-4GB (with Phi-3-mini)
- **Database Query**: <100ms

---

## 🎯 Recommended Models by Hardware

| RAM | CPU Cores | Recommended Model | Est. Speed |
|-----|-----------|-------------------|------------|
| 8GB | 4 cores | Phi-3-mini Q4 | 5-10 sec |
| 16GB | 4 cores | Phi-3-mini Q6 | 3-6 sec |
| 16GB | 8 cores | Llama-3-8B Q4 | 4-8 sec |
| 32GB | 8 cores | Mistral-7B Q6 | 2-4 sec |

---

## 🔒 Privacy & Security

- ✅ All processing happens locally
- ✅ No data sent to cloud services
- ✅ Works completely offline
- ✅ No telemetry or tracking
- ⚠️ Seller contact info is public (from OLX)

---

## 📚 Next Steps

1. **Improve Profile Extraction**: Add few-shot examples for better parsing
2. **Add FAISS Search**: Enable semantic search on descriptions
3. **Enrichment**: Add safety ratings, fuel economy data
4. **UI Enhancements**: Add filters, sorting, comparison view
5. **Export**: Allow saving recommendations as PDF

---

## 🆘 Getting Help

1. Check `README.md` for architecture overview
2. Read `local_llm_car_recommender_spec.md` for detailed spec
3. Check GitHub issues (if using version control)
4. Review test files in `tests/` for usage examples

---

## ✅ Verification Checklist

Before first run, verify:

- [ ] Python 3.10+ installed
- [ ] Dependencies installed (`pip list`)
- [ ] LLM backend configured (Ollama or GGUF model)
- [ ] Database created (`data/cars.sqlite` exists)
- [ ] `.env` file created with correct settings
- [ ] Tests pass (`python -m pytest tests/`)

---

**Ready to go!** Run `streamlit run app.py` and start finding your perfect car! 🚗
