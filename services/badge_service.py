def check_badges(score: int, streak: int):
    badges = []
    if score >= 50:
        badges.append("🧠 Quiz Beginner")
    if score >= 100:
        badges.append("🏆 Engineer Mind")
    if streak >= 5:
        badges.append("🔥 Streak Master")
    return badges
