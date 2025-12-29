from pydantic import BaseModel
from typing import Dict, Optional,List
from datetime import datetime

class QuizQuestion(BaseModel):
    question: str
    options: Dict[str, str]
    correctAnswer: str
    difficulty: str
    topic: str

# 👇 BURAYI DEĞİŞTİRİYORUZ
class SubmitAnswerRequest(BaseModel):
    userId: str
    questionId: str = "" # Hata almamak için varsayılan boş değer verebiliriz
    selected: str        # 'selectedIndex' yerine bunu ekledik (Örn: "A")
    correctAnswer: str 
      # Router'da karşılaştırma yapmak için bunu da ekledik
class QuizSessionRequest(BaseModel):
    userId: str
    score: int
    correctCount: int
    totalQuestions: int

# Geçmiş listesi için veri modeli
class QuizHistoryItem(BaseModel):
    score: int
    correctCount: int
    date: str # Frontend'e string tarih göndereceğiz

class BugHuntScoreRequest(BaseModel):
    userId: str
    score: int
    correctCount: int
    wrongCount: int
    topic: str