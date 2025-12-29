import random
from fastapi import APIRouter
from models.quiz_schema import SubmitAnswerRequest, QuizSessionRequest
from services.ai_quiz_service import generate_quiz_question
from services.game_engine import calculate_score
from services.badge_service import check_badges
from services.db import db
from firebase_admin import firestore
from models.quiz_schema import BugHuntScoreRequest

router = APIRouter(prefix="/quiz", tags=["Quiz Game"])

# ✅ GÜNCELLENMİŞ VE GENİŞLETİLMİŞ KONU LİSTESİ
TOPICS = [
    # Python & Veri Bilimi
    "Python Basics", "Python Lists", "Python Dictionaries", "Python OOP", 
    "Python Decorators", "Pandas Basics", "NumPy Basics", "Data Analysis",
    
    # Web Geliştirme
    "HTML5 Basics", "CSS3 Flexbox", "JavaScript Basics", "React Hooks", 
    "Node.js Basics", "Rest API Principles", "FastAPI Basics", "Django Basics",
    
    # Mobil (Flutter/Dart)
    "Flutter Widgets", "Dart Basics", "Flutter State Management", 
    "Flutter Navigation", "Dart Async Programming",
    
    # Veritabanı
    "SQL Basics", "NoSQL Databases", "PostgreSQL Commands", "Firebase Firestore",
    
    # DevOps & Araçlar
    "Git Commands", "Docker Basics", "Linux Command Line", "Cybersecurity Basics",
    
    # Bilgisayar Bilimleri
    "Data Structures", "Algorithms", "Object-Oriented Programming", "Design Patterns"
]

@router.get("/generate")
def generate_quiz():
    # 3. Listeden rastgele bir konu seç
    selected_topic = random.choice(TOPICS)

    # 4. Servise bu konuyu gönder
    try:
        quiz = generate_quiz_question(topic=selected_topic)
    except TypeError:
        quiz = generate_quiz_question()

    # Soruyu veritabanına kaydet
    db.collection("quiz_questions").document(quiz["id"]).set(quiz)

    return {
        "success": True,
        "question": {
            "id": quiz["id"],
            "question": quiz["question"],
            "options": quiz["options"],
            "difficulty": quiz["difficulty"],
            "topic": quiz.get("topic", selected_topic),
            "correctAnswer": quiz["correctAnswer"] 
        }
    }

@router.post("/submit")
def submit_answer(req: SubmitAnswerRequest):
    user_ref = db.collection("users").document(req.userId)
    user = user_ref.get().to_dict() or {}

    streak = user.get("streak", 0)
    score = user.get("score", 0)

    # Gelen cevabı kontrol et
    is_correct = req.selected == req.correctAnswer
    
    streak = streak + 1 if is_correct else 0
    earned = calculate_score(is_correct, streak)
    score += earned

    badges = check_badges(score, streak)

    # Kullanıcı verilerini güncelle
    user_ref.set({
        "score": score,
        "streak": streak,
        "badges": badges
    }, merge=True)

    return {
        "isCorrect": is_correct,
        "earnedPoints": earned,
        "totalScore": score,
        "badges": badges
    }

@router.post("/finish")
def finish_quiz(req: QuizSessionRequest):
    # Kullanıcının altına 'history' koleksiyonu açıp yeni bir oyun ekliyoruz
    history_ref = db.collection("users").document(req.userId).collection("history").document()
    
    game_data = {
        "score": req.score,
        "correctCount": req.correctCount,
        "totalQuestions": req.totalQuestions,
        "timestamp": firestore.SERVER_TIMESTAMP # Sunucu zamanı
    }
    
    history_ref.set(game_data)
    
    return {"success": True, "message": "Game session saved"}

@router.get("/history/{user_id}")
def get_quiz_history(user_id: str):
    # En yeniden en eskiye doğru sırala ve son 20 oyunu getir
    docs = db.collection("users").document(user_id)\
             .collection("history")\
             .order_by("timestamp", direction=firestore.Query.DESCENDING)\
             .limit(20)\
             .stream()
    
    history_list = []
    
    for doc in docs:
        data = doc.to_dict()
        
        # Tarihi okunabilir formata çevir
        dt = data.get("timestamp")
        date_str = "Tarih Yok"
        
        # Firestore Timestamp objesini datetime'a çeviriyoruz
        if dt:
            date_str = dt.strftime("%d %b %Y, %H:%M")

        history_list.append({
            "score": data.get("score", 0),
            "correctCount": data.get("correctCount", 0),
            "date": date_str
        })
        
    return history_list
# 1. BUG HUNTER SORUSU İSTE
@router.get("/bug-hunter/generate")
def generate_bug_hunt():
    from services.ai_quiz_service import generate_bug_hunt_question
    
    quiz = generate_bug_hunt_question()
    
    # Soruyu kaydet (İstersen ayrı koleksiyona atabilirsin)
    db.collection("quiz_questions").document(quiz["id"]).set(quiz)

    return {
        "success": True,
        "question": quiz 
    }

# 2. BUG HUNTER OYUNUNU BİTİR VE KAYDET
@router.post("/bug-hunter/finish")
def finish_bug_hunt(req: QuizSessionRequest):
    # Bu oyunun verilerini 'bug_history' diye AYRI bir yere kaydediyoruz
    history_ref = db.collection("users").document(req.userId).collection("bug_history").document()
    
    game_data = {
        "score": req.score,
        "correctCount": req.correctCount,
        "totalQuestions": req.totalQuestions,
        "timestamp": firestore.SERVER_TIMESTAMP
    }
    
    history_ref.set(game_data)
    
    return {"success": True, "message": "Bug Hunt session saved"}
@router.post("/save-score")
def save_bug_hunt_score(data: BugHuntScoreRequest):
    score_doc = {
        "userId": data.userId,
        "score": data.score,
        "correctCount": data.correctCount,
        "wrongCount": data.wrongCount,
        "topic": data.topic,
        "createdAt": firestore.SERVER_TIMESTAMP
    }

    db.collection("bug_hunt_scores").add(score_doc)

    return {
        "status": "success",
        "message": "Bug Hunt skoru kaydedildi"
    }