
import os
import streamlit as st
from dotenv import load_dotenv

from agents.analysis_agent import analysis_agent
from agents.strategy_agent import strategy_agent
from agents.execution_agent import execution_agent
from agents.executive_agent import executive_agent
from agents.vector_store import VectorStore

# ---------------------------------------
# Load environment variables
# ---------------------------------------
load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")
if not api_key:
    st.error("⚠️ GEMINI_API_KEY not found in .env")
    st.stop()

# ---------------------------------------
# Streamlit UI
# ---------------------------------------
st.set_page_config(page_title="Apex Wealth - Agentic AI", layout="centered")
st.title("💰 Apex Wealth - Agentic AI ")
st.caption("Your AI-powered Financial Assistant")

# Global theme CSS to align UI with a cohesive monochromatic palette
st.markdown(
    """
    <style>
    :root {
        --aw-primary: #415a77;
        --aw-primary-light: #8aa1b5;
        --aw-bg: #0d1b2a;
        --aw-bg-2: #1b263b;
        --aw-text: #e0e1dd;
    }
    html, body, .stApp { background-color: var(--aw-bg) !important; color: var(--aw-text) !important; }
    .block-container { background-color: var(--aw-bg) !important; }
    .stMarkdown, .stRadio, .stSelectbox, .stNumberInput, .stMetric { color: var(--aw-text) !important; }
    .stButton > button {
        background-color: var(--aw-primary) !important;
        color: var(--aw-text) !important;
        border: 1px solid #2d3e50 !important;
    }
    .stButton > button:hover { filter: brightness(1.05); }
    .stRadio > label, .stSelectbox label, label, .st-emotion-cache-16idsys p { color: var(--aw-text) !important; }
    .sidebar .sidebar-content { background-color: var(--aw-bg-2) !important; }
    hr { border-color: var(--aw-bg-2) !important; }
    </style>
    """,
    unsafe_allow_html=True,
)

mode = st.radio("Choose Input Mode:", ["Predefined Profile", "Manual Data"], horizontal=True)
auto_execute = st.toggle("Auto-execute strategies and persist memory", value=True)

# --- Predefined profiles ---
mock_profiles = {
    "Student": {
        "income": 15000,
        "savings_goal": 3000,
        "expenses": {
            "Rent": 5000,
            "Groceries": 4000,
            "Transport": 2000,
            "Entertainment": 2000,
            "Subscriptions": 1000,
        },
    },
    "Salaried Professional": {
        "income": 70000,
        "savings_goal": 20000,
        "expenses": {
            "Rent": 20000,
            "Groceries": 10000,
            "Transport": 7000,
            "Utilities": 5000,
            "Entertainment": 8000,
            "Subscriptions": 3000,
            "Other": 2000,
        },
    },
    "Business Owner": {
        "income": 150000,
        "savings_goal": 50000,
        "expenses": {
            "Office Rent": 30000,
            "Payroll": 40000,
            "Transport": 10000,
            "Utilities": 8000,
            "Entertainment": 10000,
            "Marketing": 15000,
            "Other": 12000,
        },
    },
}

financial_data = {}

if mode == "Predefined Profile":
    profile = st.selectbox("Select Profile", list(mock_profiles.keys()))
    financial_data = mock_profiles[profile]

else:  # Manual data entry
    st.subheader("Enter Your Financial Details")
    income = st.number_input("Monthly Income (₹)", min_value=0, value=50000, step=1000)
    savings_goal = st.number_input("Savings Goal (₹)", min_value=0, value=15000, step=1000)
    st.write("### Expenses")
    rent = st.number_input("Rent (₹)", min_value=0, value=10000, step=500)
    groceries = st.number_input("Groceries (₹)", min_value=0, value=8000, step=500)
    transport = st.number_input("Transport (₹)", min_value=0, value=3000, step=500)
    utilities = st.number_input("Utilities (₹)", min_value=0, value=2000, step=500)
    entertainment = st.number_input("Entertainment (₹)", min_value=0, value=4000, step=500)
    subs = st.number_input("Subscriptions (₹)", min_value=0, value=1000, step=500)
    other = st.number_input("Other (₹)", min_value=0, value=2000, step=500)

    financial_data = {
        "income": income,
        "savings_goal": savings_goal,
        "expenses": {
            "Rent": rent,
            "Groceries": groceries,
            "Transport": transport,
            "Utilities": utilities,
            "Entertainment": entertainment,
            "Subscriptions": subs,
            "Other": other,
        },
    }

# ------------------------
# Submit Button
# ------------------------
if st.button("Submit & Analyse"):
    # Initialize vector memory (optional). If unavailable, continue without it.
    vector_store = None
    run_id = None
    try:
        vector_store = VectorStore(persist_dir=".chroma", collection_name="apex_wealth")
        run_id = vector_store.new_run_id()
    except Exception as e:
        st.info(
            "Vector DB not available (chromadb missing). Proceeding without memory.\n"
            "Install with: pip install chromadb sentence-transformers"
        )
    # First get the initial analysis
    analysis = analysis_agent(financial_data)
    if vector_store and run_id:
        vector_store.add_document(
            text=str(analysis),
            metadata={"type": "analysis", "segment": "summary"},
            run_id=run_id,
        )
    
    # Get strategy recommendations
    strategies = strategy_agent(analysis)
    if vector_store and run_id:
        vector_store.add_document(
            text=str(strategies.get("text_recommendations", "")),
            metadata={"type": "strategy", "segment": "recommendations"},
            run_id=run_id,
        )
    
    # Create comparison analysis with strategy data
    comparison_analysis = analysis_agent(financial_data, strategies)

    st.markdown("### 🔎 Analysis Agent Output")
    st.json({k: v for k, v in analysis.items() if k not in ["bar_chart", "pie_chart"]})
    
    st.markdown("### 🥧 Current Expense Breakdown")
    st.pyplot(comparison_analysis["pie_chart"])

    st.markdown("### 🎯 Strategy Agent Recommendations")
    st.write(strategies["text_recommendations"])
    
    # Show strategy impact summary
    st.markdown("### 📈 Strategy Impact Summary")
    suggested = strategies["suggested_values"]
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric(
            "Expense Reduction", 
            f"₹{int(suggested['expense_reduction']):,}",
            f"-{int(suggested['expense_reduction']/analysis['total_expenses']*100)}%"
        )
    
    with col2:
        st.metric(
            "Savings Goal Increase", 
            f"₹{int(suggested['savings_increase']):,}",
            f"+{int(suggested['savings_increase']/analysis['savings_goal']*100)}%"
        )
    
    with col3:
        surplus_improvement = suggested['surplus'] - analysis['surplus']
        st.metric(
            "Surplus Improvement", 
            f"₹{int(surplus_improvement):,}",
            f"+{int(surplus_improvement/analysis['surplus']*100)}%" if analysis['surplus'] > 0 else "N/A"
        )
    
    # Add comparison bar chart at the end
    st.markdown("### 📊 Current vs Suggested Strategy Comparison")
    
    # Add color legend explanation
    st.markdown("""
    <div style="background-color: var(--aw-bg-2); padding: 10px; border-radius: 5px; margin-bottom: 10px;">
        <h4 style="margin: 0; color: var(--aw-text);">📋 Chart Legend:</h4>
        <p style="margin: 5px 0; color: var(--aw-text);">
            <span style="color: var(--aw-primary); font-weight: bold;">■ Dark Shades</span> = Current Scenario<br>
            <span style="color: var(--aw-primary-light); font-weight: bold;">■ Light Shades</span> = After Applying Suggested Strategy
        </p>
    </div>
    """, unsafe_allow_html=True)
    
    st.pyplot(comparison_analysis["bar_chart"])

    # Execution phase (agentic action)
    if auto_execute or st.button("Execute Strategy"):
        execution = execution_agent(analysis, strategies)
        if vector_store and run_id:
            vector_store.add_document(
                text=str(execution),
                metadata={"type": "execution", "segment": "result"},
                run_id=run_id,
            )

        st.markdown("### 🛠️ Execution Result")
        colA, colB = st.columns(2)
        with colA:
            st.subheader("Before")
            st.metric("Income", f"₹{int(analysis['income']):,}")
            st.metric("Expenses", f"₹{int(analysis['total_expenses']):,}")
            st.metric("Savings Goal", f"₹{int(analysis['savings_goal']):,}")
            st.metric("Surplus", f"₹{int(analysis['surplus']):,}")
        with colB:
            st.subheader("After")
            st.metric("Income", f"₹{int(execution['new_financials']['income']):,}")
            st.metric("Expenses", f"₹{int(execution['new_financials']['total_expenses']):,}")
            st.metric("Savings Goal", f"₹{int(execution['new_financials']['savings_goal']):,}")
            st.metric("Surplus", f"₹{int(execution['new_financials']['surplus']):,}")

        st.caption(execution.get("summary", ""))

        # Executive Agent: simulate, validate, and decide
        st.markdown("### 🧠 Executive Agent Decisioning")
        col_thr1, col_thr2 = st.columns(2)
        with col_thr1:
            min_surplus_gain = st.number_input("Min Surplus Gain (₹)", min_value=0, value=500, step=100)
        with col_thr2:
            max_risk = st.slider("Max Acceptable Risk", min_value=0.0, max_value=1.0, value=0.5, step=0.05)

        if st.button("Run Executive Agent"):
            plan = executive_agent(analysis, strategies, min_surplus_gain=min_surplus_gain, max_risk=max_risk)
            if vector_store and run_id:
                vector_store.add_document(
                    text=str(plan),
                    metadata={"type": "executive", "segment": "plan"},
                    run_id=run_id,
                )

            st.subheader("Decision Rationale")
            st.write(plan["selected"]["rationale"]) 

            st.subheader("Applied Outcome")
            newf = plan["executed"]["new_financials"]
            colE1, colE2, colE3, colE4 = st.columns(4)
            colE1.metric("Income", f"₹{int(newf['income']):,}")
            colE2.metric("Expenses", f"₹{int(newf['total_expenses']):,}")
            colE3.metric("Savings Goal", f"₹{int(newf['savings_goal']):,}")
            colE4.metric("Surplus", f"₹{int(newf['surplus']):,}")

            st.subheader("Top Simulations (Preview)")
            for i, (cand, sim) in enumerate(plan["simulations"], start=1):
                st.markdown(
                    f"{i}. Surplus Δ: ₹{int(sim['improvement']['surplus_delta']):,} • "
                    f"Risk: {sim['risk']:.2f} • Expenses→ ₹{int(cand['expenses']):,}, "
                    f"Savings→ ₹{int(cand['savings_goal']):,}"
                )

        # Retrieve similar past strategies/results
        if vector_store:
            st.markdown("### 🧠 Related Past Runs")
            query_text = strategies.get("text_recommendations", str(financial_data))
            similar = vector_store.query_similar(text=query_text, n_results=3)
            if similar and similar.get("documents"):
                for i in range(len(similar["documents"][0])):
                    meta = similar["metadatas"][0][i]
                    doc = similar["documents"][0][i]
                    st.markdown(f"- **Type**: {meta.get('type','?')} • **Run**: {meta.get('run_id','?')}\n\n{doc[:400]}…")

st.markdown("---")
st.caption("Apex Wealth • Agentic AI Project")
