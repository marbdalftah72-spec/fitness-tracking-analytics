"""Rule-based coaching recommendations from a summary dict."""


def recommend(summary):
    """summary: the dict returned by FitnessAPI.summary()."""
    tips = []
    workouts = summary.get("workouts", {})
    sleep = summary.get("sleep", {})
    nutrition = summary.get("nutrition", {})
    body = summary.get("body", {})
    targets = summary.get("targets", {})

    if workouts.get("count", 0) == 0:
        tips.append({"area": "activity", "priority": "high",
                     "message": "Log your first workout to start building a baseline."})
    elif workouts.get("count", 0) < 4:
        tips.append({"area": "activity", "priority": "medium",
                     "message": "Aim for at least 4 workouts per week for steady progress."})

    if sleep.get("nights", 0) and sleep.get("avg_hours", 8) < 7:
        tips.append({"area": "sleep", "priority": "high",
                     "message": f"Average sleep is {sleep['avg_hours']}h; target 7-9h to aid recovery."})
    if sleep.get("sleep_debt_hours", 0) >= 5:
        tips.append({"area": "sleep", "priority": "medium",
                     "message": "Sleep debt is accumulating; add 30 minutes per night this week."})

    avg_protein = nutrition.get("avg_daily", {}).get("protein_g")
    if avg_protein is not None and targets.get("protein_g") and avg_protein < targets["protein_g"]:
        tips.append({"area": "nutrition", "priority": "medium",
                     "message": f"Protein averages {avg_protein}g/day; target is {targets['protein_g']}g/day."})

    category = body.get("bmi_category")
    if category == "overweight":
        tips.append({"area": "body", "priority": "medium",
                     "message": "BMI is in the overweight range; a modest calorie deficit plus strength training helps."})
    elif category == "underweight":
        tips.append({"area": "body", "priority": "medium",
                     "message": "BMI is in the underweight range; consider a calorie surplus with adequate protein."})

    streak = summary.get("achievements", {}).get("current_streak", 0)
    if streak >= 3:
        tips.append({"area": "habit", "priority": "low",
                     "message": f"Great {streak}-day streak — protect it with a light session on rest days."})

    if not tips:
        tips.append({"area": "general", "priority": "low",
                     "message": "All tracked areas look balanced. Keep logging consistently."})
    order = {"high": 0, "medium": 1, "low": 2}
    return sorted(tips, key=lambda t: order[t["priority"]])
