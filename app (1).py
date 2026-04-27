import streamlit as st
import google.generativeai as genai
import json
import random

st.set_page_config(
    page_title="Smart Product Recommender",
    page_icon="🛍️",
    layout="wide"
)

st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Syne:wght@400;600;700&family=DM+Sans:wght@300;400;500&display=swap');

    html, body, [class*="css"] { font-family: 'DM Sans', sans-serif; }
    h1, h2, h3 { font-family: 'Syne', sans-serif !important; }

    .main { background-color: #0F0F0F; }
    .block-container { padding: 2rem 3rem; max-width: 1200px; }

    .hero { text-align: center; padding: 3rem 0 2rem; }
    .hero h1 { font-size: 3rem; font-weight: 700; color: #F5F0E8; letter-spacing: -1px; margin-bottom: 0.5rem; }
    .hero p { color: #888; font-size: 1.1rem; font-weight: 300; }

    .tag { display: inline-block; background: #1A1A1A; border: 1px solid #2A2A2A;
           color: #AAA; padding: 4px 12px; border-radius: 20px; font-size: 12px; margin: 3px; }

    .product-card {
        background: #141414;
        border: 1px solid #222;
        border-radius: 16px;
        padding: 1.25rem;
        margin-bottom: 1rem;
        transition: border-color 0.2s;
    }
    .product-card:hover { border-color: #E8C547; }
    .product-name { font-family: 'Syne', sans-serif; font-size: 1.1rem; font-weight: 600; color: #F5F0E8; margin: 0 0 4px; }
    .product-price { color: #E8C547; font-weight: 500; font-size: 1rem; }
    .product-category { color: #666; font-size: 12px; text-transform: uppercase; letter-spacing: 1px; }
    .product-reason { color: #AAA; font-size: 13px; margin-top: 8px; line-height: 1.6; }
    .match-badge { background: #1C1F12; border: 1px solid #3A4A10; color: #A8C050;
                   padding: 3px 10px; border-radius: 20px; font-size: 11px; float: right; }

    .section-title { font-family: 'Syne', sans-serif; color: #F5F0E8; font-size: 1.3rem;
                     font-weight: 600; margin: 1.5rem 0 1rem; border-left: 3px solid #E8C547;
                     padding-left: 12px; }

    .stButton>button {
        background: #E8C547 !important;
        color: #0F0F0F !important;
        border: none !important;
        border-radius: 10px !important;
        font-weight: 600 !important;
        font-family: 'Syne', sans-serif !important;
        font-size: 15px !important;
        padding: 0.6rem 2rem !important;
        width: 100%;
    }
    .stButton>button:hover { background: #D4B03C !important; }

    .stTextInput>div>div>input, .stTextArea>div>div>textarea, .stSelectbox>div>div>select {
        background: #1A1A1A !important;
        border: 1px solid #2A2A2A !important;
        color: #F5F0E8 !important;
        border-radius: 10px !important;
    }
    .stMultiSelect>div>div { background: #1A1A1A !important; border: 1px solid #2A2A2A !important; border-radius: 10px !important; }

    label { color: #AAA !important; font-size: 13px !important; }
    .stSlider>div>div>div { background: #E8C547 !important; }

    .stat-box { background: #141414; border: 1px solid #222; border-radius: 12px;
                padding: 1rem; text-align: center; }
    .stat-number { font-family: 'Syne', sans-serif; font-size: 2rem; font-weight: 700; color: #E8C547; }
    .stat-label { color: #666; font-size: 12px; text-transform: uppercase; letter-spacing: 1px; }

    div[data-testid="stExpander"] { background: #141414; border: 1px solid #222; border-radius: 12px; }
</style>
""", unsafe_allow_html=True)

# Hero
st.markdown("""
<div class="hero">
    <h1>🛍️ Smart Product Recommender</h1>
    <p>AI-powered recommendations based on your preferences, history & behaviour</p>
</div>
""", unsafe_allow_html=True)

# Sidebar
with st.sidebar:
    st.markdown("### ⚙️ Configuration")
    api_key = st.text_input("Gemini API Key", type="password", help="Get free key at aistudio.google.com")
    st.divider()
    st.markdown("### 📊 Session Stats")
    if "rec_count" not in st.session_state:
        st.session_state.rec_count = 0
    if "search_count" not in st.session_state:
        st.session_state.search_count = 0
    col_a, col_b = st.columns(2)
    with col_a:
        st.markdown(f'<div class="stat-box"><div class="stat-number">{st.session_state.rec_count}</div><div class="stat-label">Recs</div></div>', unsafe_allow_html=True)
    with col_b:
        st.markdown(f'<div class="stat-box"><div class="stat-number">{st.session_state.search_count}</div><div class="stat-label">Searches</div></div>', unsafe_allow_html=True)

# Main tabs
tab1, tab2, tab3 = st.tabs(["🎯 Get Recommendations", "🛒 Purchase History", "📈 Trending"])

# ---- TAB 1: RECOMMENDATIONS ----
with tab1:
    col1, col2 = st.columns([1, 1], gap="large")

    with col1:
        st.markdown('<div class="section-title">Your Preferences</div>', unsafe_allow_html=True)

        categories = st.multiselect("Product Categories", 
            ["Electronics", "Clothing & Fashion", "Home & Kitchen", "Sports & Fitness",
             "Books", "Beauty & Personal Care", "Toys & Games", "Automotive"],
            default=["Electronics", "Clothing & Fashion"])

        budget = st.select_slider("Budget Range (₹)", 
            options=["Under ₹500", "₹500–₹2000", "₹2000–₹5000", "₹5000–₹15000", "₹15000–₹50000", "₹50000+"],
            value="₹2000–₹5000")

        interests = st.text_input("Your Interests / Hobbies", 
            placeholder="e.g. gaming, fitness, cooking, travel, photography")

        age_group = st.selectbox("Age Group", ["18–24", "25–34", "35–44", "45–54", "55+"])

        st.markdown('<div class="section-title">Search Keywords</div>', unsafe_allow_html=True)
        keywords = st.text_input("What are you looking for?",
            placeholder="e.g. wireless earbuds, running shoes, laptop bag")

        num_recs = st.slider("Number of Recommendations", 3, 10, 5)

    with col2:
        st.markdown('<div class="section-title">Purchase History</div>', unsafe_allow_html=True)
        past_purchases = st.text_area("Recent Purchases (one per line)",
            placeholder="iPhone 14\nNike Running Shoes\nSony WH-1000XM5\nLevi's Jeans",
            height=120)

        st.markdown('<div class="section-title">Preferences</div>', unsafe_allow_html=True)
        brand_pref = st.text_input("Preferred Brands (optional)",
            placeholder="e.g. Nike, Samsung, Apple, Boat")

        avoid = st.text_input("Brands/Products to Avoid (optional)",
            placeholder="e.g. Chinese brands, leather products")

        occasion = st.selectbox("Shopping Occasion",
            ["Daily Use", "Gift", "Work/Office", "Sports/Outdoor", "Party/Special Event", "Home Upgrade"])

    st.markdown("---")
    if st.button("🔍 Get Smart Recommendations"):
        if not api_key:
            st.error("Please enter your Gemini API Key in the sidebar.")
        elif not categories:
            st.warning("Please select at least one product category.")
        else:
            st.session_state.search_count += 1
            with st.spinner("Analysing your profile and finding the best products..."):
                try:
                    genai.configure(api_key=api_key)
                    model = genai.GenerativeModel("gemini-pro")

                    prompt = f"""
You are a smart e-commerce product recommendation AI. Based on the user profile below, recommend {num_recs} products.

USER PROFILE:
- Categories of interest: {', '.join(categories)}
- Budget: {budget}
- Interests/Hobbies: {interests or 'Not specified'}
- Age group: {age_group}
- Search keywords: {keywords or 'Not specified'}
- Past purchases: {past_purchases or 'None provided'}
- Preferred brands: {brand_pref or 'No preference'}
- Avoid: {avoid or 'Nothing specific'}
- Shopping occasion: {occasion}

Return ONLY a valid JSON array (no markdown, no explanation) with exactly {num_recs} products. Each product must have:
- "name": product name (specific, realistic)
- "category": product category
- "price": realistic price in Indian Rupees as a string like "₹2,499"
- "brand": brand name
- "rating": rating from 3.5 to 5.0 as a number
- "match_score": match percentage 70-99 as integer
- "reason": 1-2 sentence explanation of why this matches the user
- "tags": array of 3 short feature tags

Make recommendations specific, realistic, and well-matched to the user profile.
"""

                    response = model.generate_content(prompt)
                    raw = response.text.strip()
                    raw = raw.replace("```json","").replace("```","").strip()
                    products = json.loads(raw)

                    st.session_state.rec_count += len(products)
                    st.session_state.last_recommendations = products

                    st.markdown(f'<div class="section-title">✨ {len(products)} Recommendations For You</div>', unsafe_allow_html=True)

                    cols = st.columns(2)
                    for i, p in enumerate(products):
                        with cols[i % 2]:
                            tags_html = "".join([f'<span class="tag">{t}</span>' for t in p.get("tags", [])])
                            st.markdown(f"""
                            <div class="product-card">
                                <span class="match-badge">⚡ {p.get('match_score', 90)}% match</span>
                                <div class="product-category">{p.get('category','')}</div>
                                <div class="product-name">{p.get('name','')}</div>
                                <div class="product-price">{p.get('price','')} &nbsp;
                                    <span style="color:#666;font-size:13px;">★ {p.get('rating','')}</span>
                                </div>
                                <div style="margin:8px 0">{tags_html}</div>
                                <div class="product-reason">{p.get('reason','')}</div>
                            </div>
                            """, unsafe_allow_html=True)

                except json.JSONDecodeError:
                    st.error("Could not parse AI response. Please try again.")
                except Exception as e:
                    st.error(f"Error: {str(e)}")

# ---- TAB 2: PURCHASE HISTORY ANALYSIS ----
with tab2:
    st.markdown('<div class="section-title">Analyse Purchase History</div>', unsafe_allow_html=True)
    st.markdown("Paste your purchase history and get insights + next best product suggestions.")

    history_input = st.text_area("Enter your purchase history",
        placeholder="Samsung Galaxy S23\nNike Air Max\nBoAt Rockerz 450\nLevi's 511 Jeans\nPhilips Air Fryer\nWildcraft Backpack",
        height=180)

    if st.button("🧠 Analyse & Suggest Next Purchase"):
        if not api_key:
            st.error("Please enter your Gemini API Key in the sidebar.")
        elif not history_input.strip():
            st.warning("Please enter your purchase history.")
        else:
            with st.spinner("Analysing your purchase patterns..."):
                try:
                    genai.configure(api_key=api_key)
                    model = genai.GenerativeModel("gemini-pro")

                    prompt = f"""
Analyse this e-commerce purchase history and provide insights.

PURCHASE HISTORY:
{history_input}

Return ONLY valid JSON (no markdown) with this structure:
{{
  "spending_style": "one sentence describing their spending style",
  "top_categories": ["cat1", "cat2", "cat3"],
  "brand_affinity": "description of brand preferences",
  "next_purchases": [
    {{"name": "product", "reason": "why they'd want this", "price": "₹X,XXX"}},
    {{"name": "product", "reason": "why they'd want this", "price": "₹X,XXX"}},
    {{"name": "product", "reason": "why they'd want this", "price": "₹X,XXX"}}
  ],
  "insight": "one interesting insight about their shopping behaviour"
}}
"""
                    response = model.generate_content(prompt)
                    raw = response.text.strip().replace("```json","").replace("```","").strip()
                    data = json.loads(raw)

                    col_x, col_y = st.columns(2)
                    with col_x:
                        st.markdown('<div class="section-title">🔍 Shopping Profile</div>', unsafe_allow_html=True)
                        st.info(f"**Style:** {data.get('spending_style','')}")
                        st.info(f"**Brands:** {data.get('brand_affinity','')}")
                        st.info(f"**Insight:** {data.get('insight','')}")
                        cats = data.get('top_categories', [])
                        st.markdown("**Top Categories:** " + " ".join([f'<span class="tag">{c}</span>' for c in cats]), unsafe_allow_html=True)

                    with col_y:
                        st.markdown('<div class="section-title">🎯 You Might Buy Next</div>', unsafe_allow_html=True)
                        for p in data.get('next_purchases', []):
                            st.markdown(f"""
                            <div class="product-card">
                                <div class="product-name">{p.get('name','')}</div>
                                <div class="product-price">{p.get('price','')}</div>
                                <div class="product-reason">{p.get('reason','')}</div>
                            </div>
                            """, unsafe_allow_html=True)

                except Exception as e:
                    st.error(f"Error: {str(e)}")

# ---- TAB 3: TRENDING ----
with tab3:
    st.markdown('<div class="section-title">🔥 Trending Products by Category</div>', unsafe_allow_html=True)

    trend_category = st.selectbox("Select Category", 
        ["Electronics", "Fashion", "Home & Kitchen", "Sports & Fitness", "Beauty"])

    if st.button("📈 Show Trending Now"):
        if not api_key:
            st.error("Please enter your Gemini API Key in the sidebar.")
        else:
            with st.spinner(f"Finding trending {trend_category} products in India..."):
                try:
                    genai.configure(api_key=api_key)
                    model = genai.GenerativeModel("gemini-pro")

                    prompt = f"""
List 6 trending {trend_category} products in India right now for online shopping.
Return ONLY a valid JSON array (no markdown) with:
- "name": product name
- "brand": brand
- "price": price in INR
- "why_trending": one sentence why it's trending
- "rating": number between 4.0 and 5.0
- "tags": 3 short tags
"""
                    response = model.generate_content(prompt)
                    raw = response.text.strip().replace("```json","").replace("```","").strip()
                    products = json.loads(raw)

                    cols = st.columns(3)
                    for i, p in enumerate(products):
                        with cols[i % 3]:
                            tags_html = "".join([f'<span class="tag">{t}</span>' for t in p.get("tags",[])])
                            st.markdown(f"""
                            <div class="product-card">
                                <div class="product-category">{p.get('brand','')}</div>
                                <div class="product-name">{p.get('name','')}</div>
                                <div class="product-price">{p.get('price','')} &nbsp;
                                    <span style="color:#666;font-size:13px;">★ {p.get('rating','')}</span>
                                </div>
                                <div style="margin:8px 0">{tags_html}</div>
                                <div class="product-reason">{p.get('why_trending','')}</div>
                            </div>
                            """, unsafe_allow_html=True)

                except Exception as e:
                    st.error(f"Error: {str(e)}")

st.divider()
st.markdown("<center><small style='color:#444'>Smart Product Recommender · Built with Streamlit + Google Gemini AI · Internship Project</small></center>", unsafe_allow_html=True)
