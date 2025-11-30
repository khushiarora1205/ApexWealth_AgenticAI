import os
from dotenv import load_dotenv
import google.generativeai as genai

import logging

load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")
genai.configure(api_key=api_key)
MODEL_NAME = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")

def strategy_agent(analysis):
    """
    Gemini-powered strategy recommendations in INR.
    """
    prompt = f"""
    You are a professional Indian financial advisor. Your role is to provide expert, personalized financial guidance directly to the user based on the analysis below. Never suggest consulting another advisor or add disclaimers. Always give clear, actionable recommendations in INR, using the rupee sign (₹) instead of $.

    Financial analysis:
    {analysis}

    Respond with 3 sections:
    1. Expense Reduction: Specific steps to reduce unnecessary spending.
    2. Savings Recommendations: Practical ways to increase savings and reach goals.
    3. Simple Investment Ideas: Easy-to-understand investment options suitable for the user's profile.
    """
    # Create the model from the configured name so it's easy to change if a model
    # is not available for your API version. We also catch errors and return a
    # sensible fallback so the Streamlit app doesn't crash when a model is
    # unavailable or unsupported for generate_content.
    model = genai.GenerativeModel(MODEL_NAME)
    try:
        response = model.generate_content(prompt)
        text = getattr(response, "text", str(response)).strip()
    except Exception as e:
        # Log the error for debugging and return a helpful message to the UI.
        logging.exception("Generative model call failed")
        err_msg = (
            f"Generative model error: {e}.\n"
            f"The configured model '{MODEL_NAME}' may not be available for your API version or may not support generate_content.\n"
            "Run `genai.list_models()` or use the provider's ListModels API to see available models and update the GEMINI_MODEL in your .env accordingly."
        )
        # Fallback: return a reasonable mock response so the rest of the app can continue.
        suggested_values = {
            "income": analysis.get("income", 0),
            "expenses": max(0, analysis.get("total_expenses", 0) - 2000),
            "savings_goal": analysis.get("savings_goal", 0) + 1000,
            "surplus": analysis.get("surplus", 0) + 1000,
            "expense_reduction": 2000,
            "savings_increase": 1000,
        }
        return {
            "text_recommendations": err_msg,
            "suggested_values": suggested_values,
        }
    # For now, mock suggested values. In production, parse these from the Gemini response.
    suggested_values = {
        "income": analysis["income"],
        "expenses": max(0, analysis["total_expenses"] - 2000),  # Example reduction
        "savings_goal": analysis["savings_goal"] + 1000,        # Example increase
        "surplus": analysis["surplus"] + 1000,                  # Example improvement
        "expense_reduction": 2000,
        "savings_increase": 1000
    }
    return {
        "text_recommendations": text,
        "suggested_values": suggested_values
    }
