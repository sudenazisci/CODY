# services/game_engine.py

def calculate_score(is_correct: bool, streak: int) -> int:
    """
    Doğru cevaba göre skor hesaplar.
    Streak arttıkça bonus verir.
    """

    if not is_correct:
        return 0

    base_score = 10
    streak_bonus = min(streak * 2, 20)  # max +20 bonus

    return base_score + streak_bonus
