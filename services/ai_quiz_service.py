import os
import json
import uuid
import requests
from dotenv import load_dotenv
import random

load_dotenv()

API_KEY = os.getenv("OPENROUTER_API_KEY")
API_URL = "https://openrouter.ai/api/v1/chat/completions"

FALLBACK_QUESTIONS = [
    {
        "q": "Yapay zeka servisine ulaşılamadı. Python'da 'print' ne işe yarar?",
        "opts": ["Ekrana yazar", "Dosya siler", "Döngü kurar", "Hata verir"],
        "ans": "A",
        "topic": "Error Fallback"
    }
]

def generate_quiz_question(topic: str = "General Programming"):
    if not API_KEY:
        print("HATA: API Key bulunamadı! .env dosyasını kontrol et.")
        return _get_fallback_question()

    # 🟢 PROMPT GÜNCELLEMESİ: Daha katı kurallar ekledik
    system_prompt = """
    Sen uzman bir yazılım eğitmenisin. Görevin verilen konuda 4 şıklı bir test sorusu hazırlamak.
    
    KURALLAR:
    1. SADECE saf bir JSON objesi döndür.
    2. Cevabın doğruluğundan %100 emin ol.
    3. "correctAnswer" alanı SADECE "A", "B", "C" veya "D" harfi olmalıdır. Yanına nokta, parantez veya boşluk koyma.
    4. Format:
    {
        "question": "Soru metni",
        "options": ["A şıkkı metni", "B şıkkı metni", "C şıkkı metni", "D şıkkı metni"],
        "correctAnswer": "A", 
        "difficulty": "medium",
        "topic": "Konu"
    }
    """

    user_prompt = f"Lütfen '{topic}' konusu hakkında Türkçe, teknik olarak doğru ve net bir soru üret."

    payload = {
        "model": "google/gemini-2.0-flash-001",
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ],
        "temperature": 0.5, # 🟢 Yaratıcılığı düşürdük ki daha tutarlı olsun
        "response_format": { "type": "json_object" }
    }

    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json",
        "HTTP-Referer": "http://localhost:8000",
        "X-Title": "Codenity Quiz App"
    }

    try:
        response = requests.post(API_URL, headers=headers, json=payload, timeout=10)
        response.raise_for_status()

        data = response.json()
        ai_content = data['choices'][0]['message']['content']
        ai_content = ai_content.replace("```json", "").replace("```", "").strip()
        
        quiz_data = json.loads(ai_content)

        if isinstance(quiz_data, list):
            quiz_data = quiz_data[0]

        # 🟢 VERİ TEMİZLİĞİ: Gelen cevabı temizle (Trim ve UpperCase)
        raw_answer = quiz_data.get("correctAnswer", "A")
        clean_answer = str(raw_answer).strip().upper().replace(")", "").replace(".", "")
        
        # Eğer cevap A,B,C,D değilse (örn: "Option A"), sadece ilk harfi al
        if len(clean_answer) > 1:
            clean_answer = clean_answer[0]

        return {
            "id": str(uuid.uuid4()),
            "question": quiz_data.get("question", "Soru yok"),
            "options": quiz_data.get("options", ["A", "B", "C", "D"]),
            "correctAnswer": clean_answer, # Temizlenmiş cevap
            "difficulty": quiz_data.get("difficulty", "medium"),
            "topic": topic
        }

    except Exception as e:
        print(f"🛑 AI Üretim Hatası: {e}")
        return _get_fallback_question()

def _get_fallback_question():
    import random
    q = random.choice(FALLBACK_QUESTIONS)
    return {
        "id": str(uuid.uuid4()),
        "question": q["q"],
        "options": q["opts"],
        "correctAnswer": q["ans"],
        "difficulty": "easy",
        "topic": "Fallback"
    }
def generate_bug_hunt_question():
    """
    Yapay zeka kullanarak rastgele bir kod hata bulma sorusu üretir.
    Diller: Python, HTML, CSS, JavaScript, C++, Dart (Flutter).
    """
    
    if not API_KEY or API_KEY == "SENIN_API_KEY_BURAYA":
        print("HATA: API Key tanımlanmamış.")
        return _get_fallback_bug_question()

    # 1. Rastgele Dil Seçimi (Dart eklendi - Codentity projesi için)
    languages = ["Python", "HTML", "CSS", "JavaScript", "C++", "Dart"]
    selected_lang = random.choice(languages)

    # 2. System Prompt (Dinamik dil ve katı JSON kuralları ile)
    system_prompt = f"""
    Sen uzman bir yazılım eğitmenisin. "Bug Avcısı" oyunu için {selected_lang} dilinde kod soruları hazırla.
    
    KURALLAR:
    1. 3-10 satırlık kısa, okunaklı bir {selected_lang} kod parçası yaz.
    2. Kodun içine YA 1 adet hata koy YA DA hiç hata koyma (Hatasız olma ihtimali %30).
    3. Hata türleri: "Syntax Error", "Logic Error", "Runtime Error" veya "Hatasız".
    4. HTML/CSS için 'Runtime Error' yerine görsel/yapısal hatalara odaklan.
    5. Açıklama (explanation) dili kesinlikle TÜRKÇE olmalı.
    6. Çıktı SADECE saf JSON formatında olmalı. Markdown (```json) kullanma.
    
    JSON FORMATI:
    {{
        "code": "Kod buraya gelecek... (Satır sonları \\n ile)", 
        "errorType": "Syntax Error", 
        "explanation": "Hatanın kısa ve öğretici Türkçe açıklaması."
    }}
    """

    # 3. User Prompt
    user_prompt = f"Lütfen {selected_lang} dilinde, orta seviye (intermediate) ve daha önce sormadığın özgün bir kod inceleme sorusu üret."

    payload = {
        "model": "google/gemini-2.0-flash-001", # Model adı sağlayıcıya göre değişebilir
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ],
        "temperature": 0.9,  # Yaratıcılık yüksek
        "response_format": { "type": "json_object" }
    }

    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json",
        "HTTP-Referer": "[https://codentity.app](https://codentity.app)", # Proje adınız
        "X-Title": "Codentity Bug Hunter"
    }

    try:
        response = requests.post(API_URL, headers=headers, json=payload, timeout=10)
        response.raise_for_status()
        data = response.json()
        
        # İçerik Çıkarma
        ai_content = data['choices'][0]['message']['content']
        
        # Temizlik (Markdown ve boşluk temizliği)
        ai_content = ai_content.replace("```json", "").replace("```", "").strip()
        
        try:
            bug_data = json.loads(ai_content)
        except json.JSONDecodeError:
            # Basit bir retry veya temizleme denemesi
            print(f"JSON Parse Hatası, ham veri: {ai_content}")
            return _get_fallback_bug_question()
        
        # Liste gelirse ilk elemanı al (Bazen AI array dönebilir)
        if isinstance(bug_data, list):
            if len(bug_data) > 0:
                bug_data = bug_data[0]
            else:
                return _get_fallback_bug_question()

        # Seçenekler
        options = ["Syntax Error", "Logic Error", "Runtime Error", "Hatasız"]
        
        # Doğru cevabı belirle
        err_type = bug_data.get("errorType", "Hatasız")
        
        # Mapping (Default: D - Hatasız)
        correct_letter = "D" 
        
        # String eşleşmesi (Case-insensitive kontrol)
        err_type_lower = err_type.lower()
        if "syntax" in err_type_lower: 
            correct_letter = "A"
        elif "logic" in err_type_lower: 
            correct_letter = "B"
        elif "runtime" in err_type_lower: 
            correct_letter = "C"

        return {
            "id": str(uuid.uuid4()),
            "question": bug_data.get("code", "// Kod yüklenemedi"), 
            "options": options,
            "correctAnswer": correct_letter,
            "explanation": bug_data.get("explanation", "Açıklama mevcut değil."),
            "difficulty": "medium",
            "topic": f"Bug Hunt ({selected_lang})"
        }

    except Exception as e:
        print(f"Bug Hunt AI Hatası: {e}")
        return _get_fallback_bug_question()

def _get_fallback_bug_question():
    """API çalışmadığında dönecek yedek (hardcoded) soru."""
    return {
        "id": str(uuid.uuid4()),
        "question": "def calculate_area(radius):\n    pi = 3.14\n    return pi * radius ^ 2  # Hata burada",
        "options": ["Syntax Error", "Logic Error", "Runtime Error", "Hatasız"],
        "correctAnswer": "B", # Logic Error
        "explanation": "Python'da üs alma işlemi '^' ile değil '**' operatörü ile yapılır. '^' operatörü XOR (bit düzeyinde özel veya) işlemidir.",
        "topic": "Fallback (Python)"
    }