# 🚗 Local LLM Car Recommendation System - Complete Architecture Documentation

**Last Updated:** December 4, 2025  
**Version:** 1.0  
**Project Type:** Conversational AI Car Recommendation System with 100% Privacy

---

## 📋 Table of Contents

1. [Project Overview](#project-overview)
2. [System Architecture](#system-architecture)
3. [Application Flow](#application-flow)
4. [File Structure & Responsibilities](#file-structure--responsibilities)
5. [Core Components Deep Dive](#core-components-deep-dive)
6. [Data Flow Diagrams](#data-flow-diagrams)
7. [Technology Stack](#technology-stack)
8. [Key Design Decisions](#key-design-decisions)
9. [Testing & Validation](#testing--validation)
10. [Future Enhancements](#future-enhancements)

---

## 🎯 Project Overview

### Purpose
A fully local, privacy-focused car recommendation system that uses AI to understand user preferences and recommend cars from a Pakistani OLX dataset. The system runs entirely offline with no external API calls (except to local Ollama instance).

### Key Features
- ✅ **100% Privacy**: All processing happens locally
- ✅ **Conversational Interface**: Natural language preference extraction
- ✅ **Hybrid Intelligence**: Combines LLM reasoning with deterministic scoring
- ✅ **Persistent Chat History**: Save and resume conversations
- ✅ **Modern UI**: Professional dark theme with loading animations
- ✅ **Comprehensive Logging**: Process tracking and debugging
- ✅ **Real Data**: 9,179 cars from OLX Pakistan

### Dataset Statistics
- **Records**: 9,179 cars
- **Price Range**: 185,000 - 5,000,000 PKR
- **Years**: 1989 - 2024
- **Database Size**: 12.4 MB
- **Source**: OLX Pakistan car listings

---

## 🏗️ System Architecture

### High-Level Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                     USER INTERFACE                           │
│                    (Streamlit App)                           │
│  - Chat interface                                            │
│  - Profile sidebar                                           │
│  - Car recommendation cards                                  │
│  - Chat history management                                   │
└────────────────────┬────────────────────────────────────────┘
                     │
                     ↓
┌─────────────────────────────────────────────────────────────┐
│               RECOMMENDATION ENGINE                          │
│  - Profile Extractor (LLM + Rules)                          │
│  - Car Searcher (SQL)                                       │
│  - Car Scorer (Deterministic)                               │
│  - Explanation Generator (LLM)                              │
└────────┬───────────────────┬────────────────────────────────┘
         │                   │
         ↓                   ↓
┌─────────────────┐  ┌──────────────────┐
│   LLM CLIENT    │  │  SQLITE DATABASE │
│  (Ollama API)   │  │  (9,179 cars)    │
│  - phi3:mini    │  │  - Indexed       │
│  - HTTP calls   │  │  - 12.4 MB       │
└─────────────────┘  └──────────────────┘
         │
         ↓
┌─────────────────────────────────────────────────────────────┐
│                    SUPPORT MODULES                           │
│  - Process Logger (tracking & timing)                       │
│  - Chat History Manager (persistence)                       │
└─────────────────────────────────────────────────────────────┘
```

### Component Interaction Flow

```
User Input → Profile Extraction → Database Search → Scoring → Explanations → Display
     ↓              ↓                  ↓               ↓           ↓              ↓
  Logging      LLM + Rules            SQL        Deterministic   LLM      Streamlit UI
                                                   Algorithm
```

---

## 🔄 Application Flow

### 1. Startup Sequence

```
main() starts
   ├── init_session_state()
   │   ├── Initialize empty messages list
   │   ├── Create UserProfile()
   │   ├── Generate unique conversation_id
   │   └── Set show_history = False
   │
   ├── init_components() [CACHED]
   │   ├── Check database exists (data/cars.sqlite)
   │   ├── Initialize OllamaClient (phi3:mini)
   │   │   ├── Verify Ollama is running
   │   │   └── Check model availability
   │   ├── Initialize RecommendationEngine
   │   │   ├── ProfileExtractor
   │   │   ├── CarSearcher
   │   │   └── CarScorer
   │   └── Initialize ChatHistoryManager
   │
   ├── Display UI
   │   ├── Header with gradient styling
   │   ├── Sidebar (profile + chat history)
   │   └── Main chat area
   │
   └── Wait for user input
```

### 2. Message Processing Flow

```
User sends message
   ↓
Logger: log_request(message)
   ↓
Add to st.session_state.messages
   ↓
Start Process: "Profile Update"
   ↓
ProfileExtractor.extract()
   ├── Try: LLM extraction
   │   ├── Build extraction prompt
   │   ├── Call Ollama API (90s timeout)
   │   └── Parse JSON response
   │
   └── Fallback: Rule-based extraction
       ├── Regex patterns for budget
       ├── Regex patterns for seats
       ├── Keyword matching for fuel
       ├── Keyword matching for transmission
       └── Use case detection
   ↓
Merge with current profile
   ↓
Check if user wants recommendations
   ├── Keywords: "recommend", "show", "find", "search"
   │
   ├── YES: Generate Recommendations
   │   ├── Start Process: "Car Search"
   │   ├── CarSearcher.search()
   │   │   ├── Build SQL query from profile
   │   │   ├── Execute query (top 10)
   │   │   └── Return car dictionaries
   │   │
   │   ├── CarScorer.score() for each car
   │   │   ├── Price fit (35%)
   │   │   ├── Age score (15%)
   │   │   ├── Mileage score (15%)
   │   │   ├── Fuel match (15%)
   │   │   ├── Transmission match (10%)
   │   │   └── Feature match (10%)
   │   │
   │   ├── Sort by total score (top 3)
   │   │
   │   └── Generate explanations
   │       ├── Start Process: "Generating Explanations"
   │       ├── For each car:
   │       │   ├── Build explanation prompt
   │       │   ├── Call LLM (300 tokens, temp=0.7)
   │       │   └── Fallback: Template-based
   │       └── Display car cards
   │
   └── NO: Generate quick guidance
       ├── Check missing profile fields
       ├── Generate directive response
       └── Suggest next actions
   ↓
Auto-save conversation
   ├── chat_history.save_conversation()
   └── Save to data/chat_history/{uuid}.json
   ↓
Rerun to refresh UI
```

### 3. Chat History Management Flow

```
Sidebar Buttons:
   ├── ➕ New Chat
   │   ├── Save current conversation
   │   ├── Generate new UUID
   │   ├── Clear messages and profile
   │   └── Rerun
   │
   ├── 📂 History (Toggle)
   │   ├── Load list of conversations
   │   ├── Display with titles
   │   └── Show message counts
   │
   └── 💾 Save
       ├── Manual save trigger
       └── Show success/info message

Conversation List:
   ├── For each saved conversation:
   │   ├── 📌 Load button
   │   │   ├── Save current conversation
   │   │   ├── Load selected conversation
   │   │   ├── Restore messages and profile
   │   │   └── Rerun
   │   │
   │   └── 🗑️ Delete button
   │       ├── Delete JSON file
   │       └── Refresh list
```

---

## 📁 File Structure & Responsibilities

```
locallm_car_recommendation_system/
│
├── 📄 app.py (687 lines)
│   ├── PURPOSE: Main Streamlit application
│   ├── RESPONSIBILITIES:
│   │   ├── UI rendering (chat interface, cards, sidebar)
│   │   ├── Session state management
│   │   ├── User input handling
│   │   ├── Orchestrating backend calls
│   │   ├── Loading indicators and progress tracking
│   │   └── Chat history UI integration
│   │
│   ├── KEY FUNCTIONS:
│   │   ├── init_components() - Initialize LLM, engine, chat history [CACHED]
│   │   ├── init_session_state() - Set up session variables
│   │   ├── display_chat_message() - Render chat bubbles
│   │   ├── display_car_card() - Modern car recommendation cards
│   │   ├── display_profile_sidebar() - Profile + chat history management
│   │   └── main() - Application entry point
│   │
│   └── CUSTOM CSS: 220+ lines of modern dark theme styling
│
├── backend/
│   │
│   ├── 📄 recommender.py (589 lines)
│   │   ├── PURPOSE: Core recommendation logic
│   │   │
│   │   ├── CLASS: UserProfile
│   │   │   ├── Fields: budget_min, budget_max, use_case, fuel_preference,
│   │   │   │         transmission, seats, parking_constraint,
│   │   │   │         mileage_priority, brand_pref, must_have, region
│   │   │   ├── Methods: to_dict(), from_dict()
│   │   │   └── PURPOSE: Structured preference storage
│   │   │
│   │   ├── CLASS: ProfileExtractor
│   │   │   ├── PURPOSE: Extract preferences from user messages
│   │   │   ├── METHODS:
│   │   │   │   ├── extract() - Main extraction (LLM + fallback)
│   │   │   │   ├── _extract_rules_based() - Regex pattern matching
│   │   │   │   ├── _build_extraction_prompt() - LLM prompt with examples
│   │   │   │   └── _parse_json_response() - JSON parsing & validation
│   │   │   │
│   │   │   ├── EXTRACTION PATTERNS:
│   │   │   │   ├── Budget: r'under\s+(\d+)\s*(?:million|m|lac|l)'
│   │   │   │   ├── Seats: r'(\d)\s*seater', r'(\d)\s*seat'
│   │   │   │   ├── Fuel: Keyword matching (petrol, diesel, etc.)
│   │   │   │   ├── Transmission: auto, automatic, manual
│   │   │   │   └── Use case: family, city, highway, business, daily
│   │   │   │
│   │   │   └── STRATEGY: LLM first, rule-based fallback
│   │   │
│   │   ├── CLASS: CarSearcher
│   │   │   ├── PURPOSE: SQL-based database search
│   │   │   ├── METHODS:
│   │   │   │   ├── search() - Main search function
│   │   │   │   └── _build_sql_query() - Dynamic SQL generation
│   │   │   │
│   │   │   ├── FILTERS:
│   │   │   │   ├── Price range (budget_min, budget_max)
│   │   │   │   ├── Fuel preference (exact match)
│   │   │   │   ├── Transmission (exact match)
│   │   │   │   ├── Brand preference (OR conditions)
│   │   │   │   └── Region (LIKE match on city/location)
│   │   │   │
│   │   │   └── SORTING: price ASC, year DESC
│   │   │
│   │   ├── CLASS: CarScorer
│   │   │   ├── PURPOSE: Deterministic scoring algorithm
│   │   │   ├── METHODS:
│   │   │   │   ├── score() - Main scoring function
│   │   │   │   ├── _score_price() - Budget fit (35% weight)
│   │   │   │   ├── _score_age() - Car age (15% weight)
│   │   │   │   ├── _score_mileage() - KMs driven (15% weight)
│   │   │   │   ├── _score_fuel() - Fuel match (15% weight)
│   │   │   │   ├── _score_transmission() - Trans match (10% weight)
│   │   │   │   └── _score_features() - Feature match (10% weight)
│   │   │   │
│   │   │   └── OUTPUT: (total_score, score_breakdown_dict)
│   │   │
│   │   └── CLASS: RecommendationEngine
│   │       ├── PURPOSE: Orchestrate all components
│   │       ├── METHODS:
│   │       │   ├── update_profile() - Extract and merge preferences
│   │       │   ├── get_recommendations() - Search, score, sort
│   │       │   ├── generate_explanation() - LLM-based reasoning
│   │       │   └── _template_explanation() - Fallback template
│   │       │
│   │       └── WORKFLOW: Extract → Search → Score → Explain
│   │
│   ├── 📄 llm_client.py (279 lines)
│   │   ├── PURPOSE: LLM backend abstraction
│   │   │
│   │   ├── CLASS: BaseLLMClient (Abstract)
│   │   │   ├── Methods: generate(), is_available()
│   │   │   └── PURPOSE: Interface for different LLM backends
│   │   │
│   │   ├── CLASS: OllamaClient
│   │   │   ├── PURPOSE: Ollama HTTP API client
│   │   │   ├── Model: phi3:mini (default)
│   │   │   ├── API: http://localhost:11434/api/generate
│   │   │   ├── Timeout: 90 seconds
│   │   │   │
│   │   │   ├── METHODS:
│   │   │   │   ├── _check_ollama() - Verify server and model
│   │   │   │   ├── generate() - HTTP POST request
│   │   │   │   └── is_available() - Health check
│   │   │   │
│   │   │   └── ERROR HANDLING:
│   │   │       ├── Connection errors
│   │   │       ├── Timeouts (fallback gracefully)
│   │   │       └── Model availability checks
│   │   │
│   │   ├── CLASS: HuggingFaceClient
│   │   │   ├── PURPOSE: Local HuggingFace models
│   │   │   ├── Uses: transformers, pipeline
│   │   │   └── STATUS: Optional backend
│   │   │
│   │   ├── CLASS: LlamaCppClient
│   │   │   ├── PURPOSE: llama.cpp GGUF models
│   │   │   ├── Uses: llama-cpp-python
│   │   │   └── STATUS: Optional backend
│   │   │
│   │   └── FUNCTION: get_llm_client()
│   │       ├── Reads LLM_BACKEND from .env
│   │       ├── Default: ollama
│   │       └── Returns appropriate client instance
│   │
│   ├── 📄 logger.py (122 lines)
│   │   ├── PURPOSE: Process tracking and debugging
│   │   │
│   │   ├── CLASS: ProcessLogger
│   │   │   ├── Tracks: Current process, timing, request count
│   │   │   │
│   │   │   ├── METHODS:
│   │   │   │   ├── log_request() - Log user messages
│   │   │   │   ├── start_process() - Mark process start with timing
│   │   │   │   ├── log_process_step() - Log intermediate steps
│   │   │   │   ├── end_process() - Mark completion with duration
│   │   │   │   ├── log_error() - Error logging with severity
│   │   │   │   ├── log_info() - General information
│   │   │   │   └── log_timeout() - Timeout warnings
│   │   │   │
│   │   │   └── OUTPUT: sys.stderr with timestamps and icons
│   │   │       ├── 👤 USER REQUEST
│   │   │       ├── ⚙️ PROCESS STARTED
│   │   │       ├── → Process step
│   │   │       ├── ✅ SUCCESS / ❌ FAILED
│   │   │       ├── ⚠️ WARNING
│   │   │       └── ⏱️ TIMEOUT
│   │   │
│   │   └── SINGLETON: logger (exported instance)
│   │
│   ├── 📄 chat_history.py (167 lines)
│   │   ├── PURPOSE: Persistent conversation storage
│   │   │
│   │   ├── CLASS: ChatHistoryManager
│   │   │   ├── Storage: data/chat_history/*.json
│   │   │   │
│   │   │   ├── METHODS:
│   │   │   │   ├── save_conversation() - Save to JSON file
│   │   │   │   │   ├── Args: conversation_id, messages, profile, title
│   │   │   │   │   ├── Auto-generates title from first message
│   │   │   │   │   └── Stores: id, title, created_at, messages, profile
│   │   │   │   │
│   │   │   │   ├── load_conversation() - Load from JSON
│   │   │   │   │   └── Returns: Full conversation dict
│   │   │   │   │
│   │   │   │   ├── list_conversations() - List all saved
│   │   │   │   │   ├── Sorted by: Most recent first
│   │   │   │   │   └── Returns: Metadata (id, title, count)
│   │   │   │   │
│   │   │   │   ├── delete_conversation() - Remove file
│   │   │   │   │   └── Returns: True/False
│   │   │   │   │
│   │   │   │   └── get_conversation_stats() - Statistics
│   │   │   │       └── Returns: Total conversations, messages, size
│   │   │   │
│   │   │   └── FILE FORMAT:
│   │   │       {
│   │   │         "id": "uuid-string",
│   │   │         "title": "First 50 chars of message",
│   │   │         "created_at": "ISO timestamp",
│   │   │         "messages": [{"role": "...", "content": "..."}],
│   │   │         "profile": {...},
│   │   │         "message_count": 4
│   │   │       }
│   │   │
│   │   └── USAGE: Auto-save after recommendations, manual save button
│   │
│   └── 📄 __init__.py
│       └── PURPOSE: Python package marker
│
├── scripts/
│   │
│   ├── 📄 ingest.py (266 lines)
│   │   ├── PURPOSE: CSV → SQLite database ingestion
│   │   │
│   │   ├── FUNCTIONS:
│   │   │   ├── clean_price() - Extract numeric price
│   │   │   ├── clean_kms() - Extract mileage
│   │   │   ├── clean_year() - Extract year as integer
│   │   │   ├── normalize_make() - Standardize manufacturer
│   │   │   ├── normalize_model() - Standardize model name
│   │   │   ├── normalize_fuel() - Standardize fuel type
│   │   │   ├── normalize_transmission() - Auto/Manual
│   │   │   ├── extract_features() - Parse feature list
│   │   │   ├── parse_image_urls() - JSON array of images
│   │   │   └── compute_age() - Calculate car age
│   │   │
│   │   ├── WORKFLOW:
│   │   │   ├── Load CSV (OLX_cars_dataset00.csv)
│   │   │   ├── Clean and normalize all fields
│   │   │   ├── Compute derived fields (age)
│   │   │   ├── Drop records with missing critical data
│   │   │   ├── Create SQLite database
│   │   │   ├── Create indexes (price, make, model, year, etc.)
│   │   │   └── Validate with sample queries
│   │   │
│   │   └── OUTPUT: data/cars.sqlite (12.4 MB)
│   │
│   └── 📄 enrich.py
│       └── PURPOSE: Future data enrichment scripts
│
├── tests/
│   │
│   └── 📄 test_scoring.py
│       ├── PURPOSE: Unit tests for scoring algorithm
│       ├── Tests: Price fit, age scoring, mileage scoring
│       └── Framework: pytest
│
├── data/
│   ├── 📁 cars.sqlite (12.4 MB)
│   │   ├── Table: cars
│   │   ├── Records: 9,179
│   │   └── Indexes: 7 (price, make, model, year, fuel, trans, age)
│   │
│   └── 📁 chat_history/
│       └── {uuid}.json files (one per conversation)
│
├── .streamlit/
│   └── 📄 config.toml
│       ├── Logger level: error (suppress verbose logs)
│       ├── Toolbar: minimal
│       └── Theme: Dark with cyan accents
│           ├── Primary: #00D9FF
│           ├── Background: #0E1117
│           └── Secondary: #1A1D29
│
├── 📄 check_setup.py (212 lines)
│   ├── PURPOSE: Diagnostic and setup verification
│   ├── CHECKS:
│   │   ├── Python version (>= 3.10)
│   │   ├── Dependencies installed
│   │   ├── Database exists and valid
│   │   ├── LLM backend available
│   │   └── Ollama model downloaded
│   └── USAGE: python check_setup.py
│
├── 📄 requirements.txt
│   ├── streamlit==1.29.0
│   ├── pandas==2.1.4
│   ├── langchain==0.1.0
│   ├── sqlalchemy==2.0.23
│   └── ... (development tools)
│
├── 📄 .env.example
│   └── Template for environment variables
│
├── 📄 README.md
│   └── Quick start guide
│
├── 📄 SETUP.md
│   └── Detailed setup instructions
│
└── 📄 local_llm_car_recommender_spec.md
    └── Original project specification
```

---

## 🔍 Core Components Deep Dive

### 1. Profile Extraction (Hybrid Approach)

**Why Hybrid?**
- LLM can understand complex natural language
- Rule-based is faster and more reliable for simple patterns
- Fallback ensures system always works even if LLM fails

**LLM Extraction Process:**
```python
1. Build prompt with:
   - Current profile JSON
   - User message
   - Extraction instructions
   - 4 examples showing input → output

2. Call Ollama API:
   - Model: phi3:mini
   - Temperature: 0.3 (deterministic)
   - Max tokens: 300
   - Timeout: 90s

3. Parse JSON response:
   - Extract JSON object with regex
   - Convert budget strings to integers
   - Validate field types

4. If fails → Trigger rule-based fallback
```

**Rule-Based Extraction Patterns:**
```python
# Budget Patterns
r'under\s+(\d+)\s*(?:million|m|lac|l)'        # "under 2 million"
r'below\s+(\d+)\s*(?:million|m|lac|l)'        # "below 2 lac"
r'(\d+)\s*(?:million|m)\s+(?:and|to)\s+(\d+)' # "2 to 3 million"

# Seats Patterns
r'(\d)\s*seater'           # "5 seater"
r'(\d)\s*seat'             # "5 seat"
r'seats?\s*(?:for|=)?\s*(\d)'  # "seats for 5"
r'(\d)\s*passenger'        # "5 passenger"

# Fuel (keyword matching)
'petrol' → 'Petrol'
'diesel' → 'Diesel'
'cng' → 'CNG'
'hybrid' → 'Hybrid'
'electric' → 'Electric'

# Transmission (keyword matching)
'automatic' or 'auto' → 'Automatic'
'manual' → 'Manual'

# Use Case (keyword matching)
'family' → 'family'
'city' or 'urban' → 'city'
'highway' or 'long' → 'highway'
'business' → 'business'
'commut' or 'daily' → 'daily'
```

**Merging Strategy:**
```python
# Current profile + New extractions = Updated profile
# Only non-null values from extraction are merged
# Existing values are preserved if not mentioned
```

---

### 2. Database Search (Deterministic SQL)

**Why SQL Instead of LLM?**
- Guaranteed accuracy
- Fast execution (milliseconds vs seconds)
- No hallucination risk
- Predictable results

**Query Building Algorithm:**
```python
SELECT * FROM cars
WHERE 
  price BETWEEN {budget_min} AND {budget_max}  # If budget specified
  AND fuel_type = {fuel_preference}             # If fuel specified
  AND transmission = {transmission}             # If trans specified
  AND (make = ? OR make = ? ...)               # If brands specified
  AND (registration_city LIKE ? OR seller_location LIKE ?)  # If region
ORDER BY price ASC, year DESC
LIMIT 10
```

**Index Performance:**
```sql
CREATE INDEX idx_price ON cars(price);
CREATE INDEX idx_make ON cars(make);
CREATE INDEX idx_model ON cars(model);
CREATE INDEX idx_year ON cars(year);
CREATE INDEX idx_fuel_type ON cars(fuel_type);
CREATE INDEX idx_transmission ON cars(transmission);
CREATE INDEX idx_age ON cars(age);
```

---

### 3. Scoring Algorithm (6-Factor Weighted)

**Why Deterministic Scoring?**
- Explainable results
- Consistent rankings
- No randomness
- Debuggable

**Scoring Weights:**
```python
{
    'price_fit': 0.35,          # Most important
    'age_score': 0.15,          # Car condition indicator
    'km_score': 0.15,           # Usage indicator
    'fuel_match': 0.15,         # User preference match
    'transmission_match': 0.10, # User preference match
    'feature_match': 0.10       # Nice-to-have features
}
```

**Scoring Logic:**

**1. Price Fit (35%)**
```python
if price <= budget_max:
    # Reward cars closer to budget (assuming value seeking)
    score = 0.7 + (price / budget_max) * 0.3
else:
    # Penalize over-budget
    overage = (price - budget_max) / budget_max
    score = max(0, 1.0 - overage)
```

**2. Age Score (15%)**
```python
if age <= 3:  return 1.0    # Almost new
elif age <= 7:  return 0.8    # Still good
elif age <= 12: return 0.5    # Getting old
else: return max(0.2, 1.0 - age/30)  # Very old
```

**3. Mileage Score (15%)**
```python
if kms <= 30000:  return 1.0    # Low mileage
elif kms <= 60000:  return 0.9    # Average
elif kms <= 100000: return 0.7    # High
elif kms <= 150000: return 0.5    # Very high
else: return max(0.2, 1.0 - kms/300000)  # Extreme
```

**4. Fuel Match (15%)**
```python
if no_preference: return 0.8  # Neutral
return 1.0 if matches else 0.3
```

**5. Transmission Match (10%)**
```python
if no_preference: return 0.8  # Neutral
return 1.0 if matches else 0.3
```

**6. Feature Match (10%)**
```python
# Count how many must-have features are present
matches = count(must_have_features in car_features)
score = matches / total_must_haves
```

**Final Score Calculation:**
```python
total_score = sum(factor_score * weight for each factor)
# Range: 0.0 to 1.0
# Higher = Better match
```

---

### 4. Explanation Generation (LLM)

**Why Use LLM Here?**
- Natural language is hard to template
- Personalized reasoning
- Considers multiple factors holistically

**Prompt Structure:**
```python
f"""Explain why this car is a good match:

Car: {year} {make} {model} - {price:,} PKR
- Mileage: {kms} km
- Fuel: {fuel_type}
- Transmission: {transmission}
- Location: {seller_location}

User Preferences:
- Budget: {budget_max:,} PKR
- Fuel: {fuel_preference or "No preference"}
- Transmission: {transmission or "No preference"}
- Use: {use_case or "General"}

Scoring Breakdown:
- Price fit: {price_fit:.2f}
- Age score: {age_score:.2f}
- Mileage score: {km_score:.2f}

Provide:
1. Brief description (1 sentence)
2. 2-3 pros (bullet points)
3. 1-2 cons or considerations (bullet points)

Keep it concise and helpful."""
```

**Fallback Template:**
```python
if LLM fails:
    # Build explanation from score breakdown
    - High price_fit → "Well within your budget"
    - High age_score → "Relatively new car"
    - High km_score → "Low mileage for the year"
    - Fuel match → "Matches your fuel preference"
    - Low age_score → "Older model, check condition"
    - Low km_score → "Higher mileage, may need maintenance"
```

---

## 📊 Data Flow Diagrams

### Complete Request-Response Flow

```
┌─────────────────────────────────────────────────────────────────┐
│ USER: "Show me petrol cars under 2 million for family use"     │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ↓
┌─────────────────────────────────────────────────────────────────┐
│ Logger: log_request()                                           │
│ Output: [15:42:30] 👤 USER REQUEST #3                          │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ↓
┌─────────────────────────────────────────────────────────────────┐
│ ProfileExtractor.extract()                                       │
│   ├── LLM Extraction (90s timeout)                             │
│   │   ├── Prompt: Current profile + message + examples         │
│   │   ├── Ollama API call                                      │
│   │   └── Parse: {"budget_max": 2000000, "fuel_preference":   │
│   │              "Petrol", "use_case": "family"}               │
│   │                                                             │
│   └── Merge with current profile                               │
│       ├── budget_max: 2000000                                  │
│       ├── fuel_preference: "Petrol"                            │
│       ├── use_case: "family"                                   │
│       └── [Other fields unchanged]                             │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ↓
┌─────────────────────────────────────────────────────────────────┐
│ Check for recommendation keywords                               │
│ Keywords: recommend, show, find, search                         │
│ Result: ✅ YES                                                  │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ↓
┌─────────────────────────────────────────────────────────────────┐
│ CarSearcher.search(profile, top_k=10)                           │
│   ├── Build SQL:                                               │
│   │   SELECT * FROM cars                                       │
│   │   WHERE price <= 2000000                                   │
│   │     AND fuel_type = 'Petrol'                              │
│   │   ORDER BY price ASC, year DESC                           │
│   │   LIMIT 10                                                 │
│   │                                                             │
│   └── Execute query                                            │
│       ├── Result: 287 matching cars                            │
│       └── Return: Top 10                                       │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ↓
┌─────────────────────────────────────────────────────────────────┐
│ CarScorer.score() for each car                                  │
│   ├── Car 1: 2018 Honda Civic - 1,850,000 PKR                 │
│   │   ├── price_fit: 0.92 (× 0.35 = 0.322)                   │
│   │   ├── age_score: 0.80 (× 0.15 = 0.120)                   │
│   │   ├── km_score: 0.90 (× 0.15 = 0.135)                    │
│   │   ├── fuel_match: 1.00 (× 0.15 = 0.150)                  │
│   │   ├── trans_match: 0.80 (× 0.10 = 0.080)                 │
│   │   ├── feature_match: 0.80 (× 0.10 = 0.080)               │
│   │   └── TOTAL: 0.887                                        │
│   │                                                             │
│   ├── Car 2: 2017 Toyota Corolla - 1,750,000 PKR              │
│   │   └── TOTAL: 0.852                                        │
│   │                                                             │
│   └── ... (8 more cars)                                        │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ↓
┌─────────────────────────────────────────────────────────────────┐
│ Sort by score descending, take top 3                            │
│   1. Honda Civic (0.887)                                        │
│   2. Toyota Corolla (0.852)                                     │
│   3. Suzuki Swift (0.834)                                       │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ↓
┌─────────────────────────────────────────────────────────────────┐
│ Generate explanations (for each car)                            │
│   ├── Car 1: Honda Civic                                       │
│   │   ├── Build explanation prompt                             │
│   │   ├── Call LLM (300 tokens, temp=0.7)                     │
│   │   └── Result: "This 2018 Honda Civic is an excellent..."  │
│   │                                                             │
│   ├── Car 2: Toyota Corolla                                    │
│   │   └── Result: "The 2017 Corolla offers..."                │
│   │                                                             │
│   └── Car 3: Suzuki Swift                                      │
│       └── Result: "A great compact option..."                  │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ↓
┌─────────────────────────────────────────────────────────────────┐
│ Display car cards with:                                         │
│   ├── Image (first from image_urls)                            │
│   ├── Title: 2018 Honda Civic                                  │
│   ├── Price: 1,850,000 PKR                                     │
│   ├── Specs: Mileage, Fuel, Transmission, Location            │
│   ├── Match Score: 88.7% with progress bar                     │
│   ├── Explanation: LLM-generated reasoning                     │
│   └── Link: View Original Listing                              │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ↓
┌─────────────────────────────────────────────────────────────────┐
│ Auto-save conversation                                          │
│   ├── chat_history.save_conversation()                         │
│   ├── File: data/chat_history/{uuid}.json                      │
│   └── Content: messages, profile, title, timestamp             │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ↓
┌─────────────────────────────────────────────────────────────────┐
│ st.rerun() - Refresh UI with updated state                     │
└─────────────────────────────────────────────────────────────────┘
```

---

## 🛠️ Technology Stack

### Core Technologies

| Component | Technology | Version | Purpose |
|-----------|-----------|---------|---------|
| **UI Framework** | Streamlit | 1.29.0 | Web interface, chat UI, reactivity |
| **LLM Runtime** | Ollama | Latest | Local LLM serving (phi3:mini) |
| **LLM Model** | phi3:mini | 3.8B params | Profile extraction, explanations |
| **Database** | SQLite | Built-in | Car data storage, fast queries |
| **Data Processing** | Pandas | 2.1.4 | CSV cleaning, data transformation |
| **ORM** | SQLAlchemy | 2.0.23 | Database abstraction (optional) |
| **LLM Integration** | LangChain | 0.1.0 | LLM abstraction layer |
| **HTTP Client** | requests | Built-in | Ollama API calls |

### Development Tools

| Tool | Purpose |
|------|---------|
| **pytest** | Unit testing |
| **black** | Code formatting |
| **ruff** | Linting |
| **python-dotenv** | Environment variables |

### System Requirements

- **Python**: 3.10+ (3.13.5 recommended)
- **RAM**: 4GB minimum (8GB recommended)
- **Disk**: 15GB (3GB for model, 12MB for database)
- **OS**: Windows, macOS, Linux
- **Ollama**: Installed and running

---

## 💡 Key Design Decisions

### 1. Why Hybrid (LLM + Deterministic)?

**Decision**: Use LLM for understanding, deterministic logic for execution

**Rationale**:
- LLMs are great at natural language understanding
- Deterministic logic is faster, predictable, debuggable
- Fallback to rules ensures system always works
- Best of both worlds: flexibility + reliability

**Trade-offs**:
- ✅ More robust than pure LLM
- ✅ Faster than pure LLM for search/scoring
- ⚠️ More code complexity
- ⚠️ Need to maintain both LLM prompts and rules

---

### 2. Why Ollama Over HuggingFace/LlamaCpp?

**Decision**: Ollama as primary backend

**Rationale**:
- Simple HTTP API (no library dependencies)
- Easy model management (ollama pull, ollama list)
- Handles model loading automatically
- Good community support
- Fast inference (optimized for CPU/GPU)

**Trade-offs**:
- ✅ Easiest setup for users
- ✅ Most reliable
- ⚠️ Requires separate installation
- ⚠️ One more service to run

---

### 3. Why SQLite Over PostgreSQL/MongoDB?

**Decision**: SQLite for data storage

**Rationale**:
- Zero configuration (no server setup)
- Single file database (portable)
- Fast for read-heavy workloads
- Perfect for 9K records
- Python built-in support

**Trade-offs**:
- ✅ Simple deployment
- ✅ No external dependencies
- ✅ Fast queries with indexes
- ⚠️ Not suitable for multi-user write-heavy apps
- ⚠️ Limited concurrency (fine for single user)

---

### 4. Why Streamlit Over Flask/FastAPI?

**Decision**: Streamlit for UI

**Rationale**:
- Rapid development (declarative UI)
- Built-in chat interface
- Session state management
- Automatic reactivity
- No frontend code needed

**Trade-offs**:
- ✅ Fastest time to market
- ✅ Beautiful default UI
- ✅ Perfect for data apps
- ⚠️ Less flexible than React/Vue
- ⚠️ Not ideal for complex workflows

---

### 5. Why Store Chat History Locally?

**Decision**: JSON files instead of database

**Rationale**:
- Simple implementation
- Easy to inspect/debug
- Human-readable format
- No schema management
- Perfect for low volume

**Trade-offs**:
- ✅ Simple and reliable
- ✅ No database queries needed
- ⚠️ Slower for large numbers of conversations
- ⚠️ No advanced querying

---

### 6. Why 6-Factor Scoring Algorithm?

**Decision**: Price (35%), Age (15%), Mileage (15%), Fuel (15%), Transmission (10%), Features (10%)

**Rationale**:
- Price is most important factor in car buying
- Age and mileage indicate condition
- Fuel and transmission are strong preferences
- Features are nice-to-have
- Weights based on car buying research

**Trade-offs**:
- ✅ Explainable results
- ✅ Matches user expectations
- ⚠️ Weights are subjective
- ⚠️ Could add more factors (brand reputation, safety)

---

## 🧪 Testing & Validation

### Unit Tests

**Location**: `tests/test_scoring.py`

**Coverage**:
- ✅ Price scoring logic
- ✅ Age scoring thresholds
- ✅ Mileage scoring
- ✅ Fuel matching
- ✅ Transmission matching
- ✅ Overall score calculation

**Run**: `pytest tests/`

### Manual Testing Checklist

**Profile Extraction**:
- [x] "Show me cars under 2 million" → budget_max extracted
- [x] "petrol automatic" → fuel + transmission extracted
- [x] "5 seater family car" → seats + use_case extracted
- [x] "between 1 and 2 million" → budget_min and budget_max extracted

**Recommendation Generation**:
- [x] Returns top 3 cars
- [x] Cars match profile preferences
- [x] Scores are in 0-1 range
- [x] Explanations are relevant

**Chat History**:
- [x] Conversations save automatically
- [x] Can load previous conversations
- [x] Delete works correctly
- [x] Profile restores correctly

**Error Handling**:
- [x] Ollama not running → shows error message
- [x] Model not found → suggests installation
- [x] Database missing → shows setup instructions
- [x] LLM timeout → falls back to rule-based extraction

---

## 🚀 Future Enhancements

### Short-Term (Next Sprint)

1. **Enhanced Extraction Patterns**
   - Brand preferences: "Honda or Toyota"
   - Must-have features: "sunroof", "leather seats"
   - Mileage priority: "low mileage preferred"
   - Color preferences: "white or silver"

2. **Improved Scoring**
   - Brand reputation factor (5%)
   - Safety rating factor (5%)
   - Fuel efficiency factor (5%)
   - Adjust weights dynamically based on use_case

3. **Better Explanations**
   - Include comparison with similar cars
   - Mention nearby alternatives
   - Highlight unique selling points
   - Add maintenance cost estimates

### Mid-Term (1-2 Months)

4. **Image Analysis**
   - Use vision model to assess car condition from images
   - Detect damage, modifications
   - Verify claimed features

5. **Semantic Search**
   - Add FAISS for similarity search
   - "Cars similar to Honda Civic"
   - "Show me alternatives"

6. **Multi-Language Support**
   - Urdu language understanding
   - Roman Urdu support
   - Bilingual UI

### Long-Term (3-6 Months)

7. **Market Analysis**
   - Price trend analysis
   - "Is this a good deal?"
   - Historical price data
   - Depreciation calculator

8. **Comparison Mode**
   - Side-by-side car comparison
   - Detailed spec comparison
   - Price vs features analysis

9. **Export Features**
   - Export recommendations to PDF
   - Share conversations
   - Email reports

10. **Advanced Filtering**
    - Slider for budget range
    - Multi-select for brands
    - Visual filters for features
    - Interactive map for location

---

## 📚 Additional Resources

### Documentation Files

- **SETUP.md**: Installation and setup guide
- **README.md**: Quick start guide
- **local_llm_car_recommender_spec.md**: Original specification
- **ARCHITECTURE.md**: This file (complete system documentation)

### Key Code Sections to Study

1. **Profile Extraction**: `backend/recommender.py` lines 45-240
2. **Scoring Algorithm**: `backend/recommender.py` lines 332-445
3. **LLM Integration**: `backend/llm_client.py` lines 29-100
4. **Chat History**: `backend/chat_history.py` entire file
5. **UI Styling**: `app.py` lines 35-255 (custom CSS)

### External Dependencies Documentation

- **Streamlit**: https://docs.streamlit.io
- **Ollama**: https://ollama.ai/docs
- **SQLite**: https://www.sqlite.org/docs.html
- **Pandas**: https://pandas.pydata.org/docs
- **LangChain**: https://python.langchain.com/docs

---

## 🎓 Understanding the Code Flow

### If You're New to This Codebase

**Start Here**:
1. Read `README.md` - Understand what the app does
2. Read `SETUP.md` - Set up your environment
3. Run `python check_setup.py` - Verify setup
4. Run `streamlit run app.py` - See it in action
5. Read this file (ARCHITECTURE.md) - Understand the internals

**Then Explore**:
1. `app.py` → See how UI works
2. `backend/recommender.py` → Understand core logic
3. `backend/llm_client.py` → See LLM integration
4. `scripts/ingest.py` → Understand data pipeline

**Try Modifications**:
1. Change scoring weights in `CarScorer`
2. Add new extraction patterns in `ProfileExtractor`
3. Modify UI styling in `app.py` custom CSS
4. Add new fields to `UserProfile`

---

## 📞 Support & Troubleshooting

### Common Issues

**Issue**: "Cannot connect to Ollama"
- **Solution**: Run `ollama serve` in separate terminal

**Issue**: "Model phi3:mini not found"
- **Solution**: Run `ollama pull phi3:mini`

**Issue**: "Database not found"
- **Solution**: Run `python scripts/ingest.py`

**Issue**: "LLM extraction always fails"
- **Solution**: Check Ollama logs, try different model

**Issue**: "No recommendations found"
- **Solution**: Relax budget constraint or preferences

---

## 🏁 Conclusion

This is a **production-ready local LLM application** with:
- ✅ Complete privacy (100% local processing)
- ✅ Robust architecture (LLM + deterministic hybrid)
- ✅ Modern UI (professional dark theme)
- ✅ Persistent storage (chat history)
- ✅ Comprehensive logging (debugging and tracking)
- ✅ Real data (9,179 Pakistan cars)

The system is designed to be:
- **Extensible**: Easy to add new features
- **Maintainable**: Clear separation of concerns
- **Debuggable**: Comprehensive logging throughout
- **Reliable**: Fallbacks for every failure point
- **Fast**: Optimized queries and caching

**Total Lines of Code**: ~2,000 lines
**Documentation**: ~1,000 lines
**Test Coverage**: Core scoring logic

---

*End of Architecture Documentation*
