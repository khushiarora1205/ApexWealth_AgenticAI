# 💰 Apex Wealth - Agentic AI Financial Assistant

**Apex Wealth** is an intelligent, agent-based financial assistant powered by **Generative AI (Google Gemini)** and **Machine Learning**. It analyzes your financial situation, formulates personalized strategies, simulates outcomes, and autonomously decides on the best course of action to optimize your financial health.

## 🚀 Features

The application is built on a modular "Agentic" architecture where specialized agents work together:

* **📊 Analysis Agent**:
    * Uses a **Machine Learning model** (Decision Tree Classifier) to predict financial health status (Good, At Risk, Bad).
    * Generates visual insights including expense breakdowns and goal gap analysis.
* **🧠 Strategy Agent**:
    * Powered by **Google Gemini (AI)**.
    * Provides qualitative, actionable advice on expense reduction, savings growth, and investment ideas tailored to the Indian market (₹).
* **🛠️ Execution Agent**:
    * Calculates the concrete impact of suggested strategies.
    * Simulates "Before vs. After" scenarios for income, expenses, and savings.
* **⚖️ Executive Agent**:
    * The "decision maker" of the system.
    * Generates multiple candidate scenarios.
    * Simulates outcomes and validates them against **Risk vs. Reward** thresholds.
    * Selects the optimal plan that maximizes surplus while minimizing risk.

## 🛠️ Tech Stack

* **Frontend**: [Streamlit](https://streamlit.io/)
* **AI/LLM**: Google Gemini API (`gemini-2.5-flash`)
* **Machine Learning**: Scikit-Learn (Decision Trees)
* **Language**: Python 3.10+
