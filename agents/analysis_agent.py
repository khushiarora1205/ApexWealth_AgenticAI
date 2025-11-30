import matplotlib.pyplot as plt
plt.style.use('dark_background')
import joblib

# Load the trained model
model = joblib.load("models/financial_model.pkl")

def analysis_agent(financial_data, strategy_data=None):
    """ML + Rule-based analysis with optional strategy comparison"""
    income = financial_data["income"]
    savings_goal = financial_data["savings_goal"]
    expenses = financial_data["expenses"]

    total_expenses = sum(expenses.values())
    surplus = income - total_expenses
    goal_gap = surplus - savings_goal

    # Predict financial health using ML model
    features = [[income, total_expenses, savings_goal, surplus]]
    prediction = model.predict(features)[0]

    insights = []
    if prediction == "Bad":
        insights.append("⚠️ Financial health is poor. Expenses exceed savings target.")
    elif prediction == "At Risk":
        insights.append("⚠️ Financial health is at risk. Surplus is low compared to savings goal.")
    else:
        insights.append("✅ Financial health is good. You are meeting savings goals.")

    analysis = {
        "income": income,
        "total_expenses": total_expenses,
        "surplus": surplus,
        "savings_goal": savings_goal,
        "extra_surplus": goal_gap,
        "financial_health": prediction,
        "insights": insights
    }

    # --- Visualization: Comparison Bar Chart + Pie Charts ---
    if strategy_data:
        # Create comparison bar chart
        fig_bar, ax1 = plt.subplots(figsize=(12, 6))
        fig_bar.patch.set_alpha(0)
        ax1.patch.set_alpha(0)
        
        categories = ["Income", "Expenses", "Savings Goal", "Surplus"]
        current_values = [income, total_expenses, savings_goal, surplus]
        suggested_values = [
            strategy_data["suggested_values"]["income"],
            strategy_data["suggested_values"]["expenses"],
            strategy_data["suggested_values"]["savings_goal"],
            strategy_data["suggested_values"]["surplus"]
        ]
        
        x = range(len(categories))
        width = 0.35
        
        bars1 = ax1.bar([i - width/2 for i in x], current_values, width, 
                       color=['green', 'red', 'blue', 'orange'], alpha=0.7)
        bars2 = ax1.bar([i + width/2 for i in x], suggested_values, width,
                       color=['lightgreen', 'lightcoral', 'lightblue', 'moccasin'], alpha=0.7)
        
        ax1.set_xlabel('Financial Categories')
        ax1.set_ylabel('Amount (₹)')
        ax1.set_title('Current vs Suggested Financial Strategy Comparison')
        ax1.set_xticks(x)
        ax1.set_xticklabels(categories)
        
        # Add value labels on bars
        for bars in [bars1, bars2]:
            for bar in bars:
                height = bar.get_height()
                ax1.text(bar.get_x() + bar.get_width()/2., height,
                        f'₹{int(height):,}', ha='center', va='bottom', fontsize=8)
        
        plt.tight_layout()
    else:
        # Original single bar chart
        fig_bar, ax1 = plt.subplots()
        fig_bar.patch.set_alpha(0)
        ax1.patch.set_alpha(0)
        categories = ["Income", "Expenses", "Savings Goal", "Surplus"]
        values = [income, total_expenses, savings_goal, surplus]
        bars = ax1.bar(categories, values, color=["green", "red", "blue", "orange"])
        ax1.set_title("Financial Overview")
        ax1.set_ylabel("Amount (₹)")
        for bar in bars:
            height = bar.get_height()
            ax1.text(bar.get_x() + bar.get_width()/2., height, f'₹{height}', ha='center', va='bottom')

    # Pie chart for expense breakdown
    fig_pie, ax2 = plt.subplots()
    fig_pie.patch.set_alpha(0)
    ax2.patch.set_alpha(0)
    labels = list(expenses.keys())
    sizes = list(expenses.values())
    wedges, texts, autotexts = ax2.pie(sizes, labels=labels, autopct='%1.1f%%', startangle=90)
    for text in texts:
        text.set_color('white')
    for text in autotexts:
        text.set_color('black')
    # ax2.set_title("Expense Breakdown")

    analysis["bar_chart"] = fig_bar
    analysis["pie_chart"] = fig_pie

    return analysis