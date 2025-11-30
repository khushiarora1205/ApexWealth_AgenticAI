from typing import Dict, Any


def execution_agent(analysis: Dict[str, Any], strategy: Dict[str, Any]) -> Dict[str, Any]:
    """
    Apply strategy suggestions to current financials and compute resulting metrics.
    Returns a structured execution result for display and storage.
    """
    suggested = strategy.get("suggested_values", {})

    # Derive baseline values
    baseline_income = analysis.get("income", 0)
    baseline_expenses = analysis.get("total_expenses", 0)
    baseline_savings_goal = analysis.get("savings_goal", 0)
    baseline_surplus = analysis.get("surplus", baseline_income - baseline_expenses)

    # Apply suggested values with safe fallbacks
    new_income = suggested.get("income", baseline_income)
    new_expenses = suggested.get("expenses", max(0, baseline_expenses))
    new_savings_goal = suggested.get("savings_goal", baseline_savings_goal)
    new_surplus = new_income - new_expenses

    executed_changes = {
        "income_change": new_income - baseline_income,
        "expenses_change": new_expenses - baseline_expenses,
        "savings_goal_change": new_savings_goal - baseline_savings_goal,
        "surplus_change": new_surplus - baseline_surplus,
    }

    new_financials = {
        "income": new_income,
        "total_expenses": new_expenses,
        "savings_goal": new_savings_goal,
        "surplus": new_surplus,
    }

    summary = (
        f"Applied strategy: income {baseline_income}→{new_income}, "
        f"expenses {baseline_expenses}→{new_expenses}, "
        f"savings goal {baseline_savings_goal}→{new_savings_goal}, "
        f"surplus {baseline_surplus}→{new_surplus}."
    )

    return {
        "executed_changes": executed_changes,
        "new_financials": new_financials,
        "summary": summary,
        "text": strategy.get("text_recommendations", ""),
    }


