from typing import Dict, Any, List, Optional, Tuple

from .execution_agent import execution_agent


def _generate_candidate_actions(analysis: Dict[str, Any], strategy: Dict[str, Any]) -> List[Dict[str, Any]]:
    """
    Produce a small set of candidate actions derived from the strategy's suggested values
    and pragmatic adjustments, to allow scenario testing.
    """
    base = strategy.get("suggested_values", {})

    income = analysis.get("income", 0)
    total_expenses = analysis.get("total_expenses", 0)
    savings_goal = analysis.get("savings_goal", 0)

    # Baseline suggested from Strategy Agent
    baseline = {
        "income": base.get("income", income),
        "expenses": max(0, base.get("expenses", total_expenses)),
        "savings_goal": base.get("savings_goal", savings_goal),
    }

    # Variants: different degrees of expense reduction and savings goal increase
    variants = []
    for expense_factor in [1.0, 0.98, 0.95]:
        for savings_delta in [0, 500, 1000]:
            variant = {
                "income": baseline["income"],
                "expenses": max(0, int(total_expenses * expense_factor)),
                "savings_goal": baseline["savings_goal"] + savings_delta,
            }
            variants.append(variant)

    # Unique candidates (dedup)
    seen = set()
    candidates = []
    for v in [baseline] + variants:
        key = (v["income"], v["expenses"], v["savings_goal"])
        if key not in seen:
            seen.add(key)
            candidates.append(v)

    return candidates


def _simulate_outcome(analysis: Dict[str, Any], candidate: Dict[str, Any]) -> Dict[str, Any]:
    """
    Compute projected surplus, improvement, and a simple risk score for a candidate scenario.
    Risk score is a heuristic: more aggressive expense cuts raise risk slightly; improving surplus reduces risk.
    """
    base_surplus = analysis.get("surplus", analysis.get("income", 0) - analysis.get("total_expenses", 0))
    income = candidate["income"]
    expenses = candidate["expenses"]
    savings_goal = candidate["savings_goal"]
    surplus = income - expenses

    # Heuristic risk: lower expenses too much may be risky; but higher surplus reduces risk
    expense_cut = max(0, analysis.get("total_expenses", 0) - expenses)
    risk = 0.2 + 0.00002 * expense_cut - 0.00001 * max(0, surplus - base_surplus)
    risk = max(0.0, min(1.0, risk))

    return {
        "projected": {
            "income": income,
            "expenses": expenses,
            "savings_goal": savings_goal,
            "surplus": surplus,
        },
        "improvement": {
            "surplus_delta": surplus - base_surplus,
            "expense_cut": expense_cut,
        },
        "risk": risk,
    }


def _validate(candidate_sim: Dict[str, Any], min_surplus_gain: int, max_risk: float) -> bool:
    return candidate_sim["improvement"]["surplus_delta"] >= min_surplus_gain and candidate_sim["risk"] <= max_risk


def executive_agent(
    analysis: Dict[str, Any],
    strategy: Dict[str, Any],
    *,
    min_surplus_gain: int = 500,
    max_risk: float = 0.5,
) -> Dict[str, Any]:
    """
    Orchestrates: prioritization -> simulation -> validation -> selection -> execution.
    Returns a structured plan with rationale and the executed outcome.
    """
    candidates = _generate_candidate_actions(analysis, strategy)

    simulations: List[Tuple[Dict[str, Any], Dict[str, Any]]] = []
    for c in candidates:
        sim = _simulate_outcome(analysis, c)
        simulations.append((c, sim))

    # Filter by constraints
    valid = [(c, s) for (c, s) in simulations if _validate(s, min_surplus_gain, max_risk)]
    if not valid:
        # Fall back to best surplus improvement even if risk is high
        valid = simulations

    # Select best by largest surplus delta, then lowest risk
    best_candidate, best_sim = max(
        valid,
        key=lambda cs: (cs[1]["improvement"]["surplus_delta"], -cs[1]["risk"]),
    )

    # Execute the selected plan
    chosen_strategy = {
        "text_recommendations": strategy.get("text_recommendations", ""),
        "suggested_values": {
            "income": best_candidate["income"],
            "expenses": best_candidate["expenses"],
            "savings_goal": best_candidate["savings_goal"],
            "surplus": best_candidate["income"] - best_candidate["expenses"],
            "expense_reduction": analysis.get("total_expenses", 0) - best_candidate["expenses"],
            "savings_increase": best_candidate["savings_goal"] - analysis.get("savings_goal", 0),
        },
    }

    executed = execution_agent(analysis, chosen_strategy)

    rationale = (
        "Selected plan maximizes surplus improvement within risk threshold. "
        f"Surplus Δ: {best_sim['improvement']['surplus_delta']}, "
        f"Risk: {best_sim['risk']:.2f}."
    )

    return {
        "candidates_tested": len(candidates),
        "simulations": simulations[:6],  # cap for UI brevity
        "selected": {
            "candidate": best_candidate,
            "simulation": best_sim,
            "rationale": rationale,
        },
        "executed": executed,
    }


