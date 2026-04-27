# 🛍️ Smart Product Recommendation System

An AI-powered e-commerce product recommendation system built with Streamlit and Google Gemini AI.

## Features
- **Smart Recommendations** — based on preferences, budget, interests, age group & keywords
- **Purchase History Analysis** — analyses past purchases and predicts next buys
- **Trending Products** — shows what's hot right now by category
- **Match Score** — each product gets a % match score
- **Session Stats** — tracks recommendations and searches

## How to Run Locally

### 1. Clone the repo
```bash
git clone https://github.com/YOUR_USERNAME/smart-product-recommendation.git
cd smart-product-recommendation
```

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

### 3. Get a free Gemini API Key
- Go to https://aistudio.google.com
- Sign in with Google → Click "Get API Key"

### 4. Run the app
```bash
streamlit run app.py
```

Open http://localhost:8501 in your browser and enter your API key.

## Deploy Free on Streamlit Cloud
1. Push to GitHub
2. Go to https://share.streamlit.io
3. Connect repo → set main file as `app.py` → Deploy
4. Get a free public link!

## Tech Stack
- Python
- Streamlit
- Google Gemini AI (gemini-pro)

## Project Structure
```
smart-product-recommendation/
├── app.py              # Main application
├── requirements.txt    # Dependencies
└── README.md           # Documentation
```

## Internship Project
Demonstrates: Generative AI, Prompt Engineering, LLM APIs, Streamlit UI, JSON parsing
