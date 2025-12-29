import os
import random
import requests
from dotenv import load_dotenv
from services.prompt_service import (
    SYSTEM_PROMPT,
    SYSTEM_PROMPT_MANAGER_CHAT,
    PROJECT_ANALYSIS_PROMPT
)

load_dotenv()

OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"


# ----------------------------------------
#  GENEL OPENROUTER CHAT İŞLEMCİSİ
# ----------------------------------------
def call_openrouter(system_prompt: str, user_message: str):
    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "Content-Type": "application/json"
    }

    payload = {
        "model": "deepseek/deepseek-chat",  # ÜCRETSİZ MODEL
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_message}
        ]
    }

    response = requests.post(OPENROUTER_URL, headers=headers, json=payload)
    data = response.json()

    if "choices" not in data:
        print("OPENROUTER ERROR:", data)
        return "⚠️ Yapay zeka yanıt üretemedi, lütfen tekrar deneyin."

    return data["choices"][0]["message"]["content"]


# ----------------------------------------
#  PROJE OLUŞTURMA (JSON çıkış)
# ----------------------------------------
def generate_project_json(message: str):
    styles = [
        "motive edici ton",
        "samimi anlatım",
        "teknik bir üslup",
        "öz bir anlatım",
        "detaylı açıklayıcı ton"
    ]
    style = random.choice(styles)

    prompt = f"""
{SYSTEM_PROMPT}

Şu ifade biçimiyle cevap üret: {style}

Kullanıcı mesajı:
{message}
"""

    return call_openrouter(SYSTEM_PROMPT, prompt)


# ----------------------------------------
#  MANAGER CHAT (SOHBET MODU)
# ----------------------------------------
def generate_manager_chat_reply(message: str):
    styles = [
        "samimi ton",
        "teknik ton",
        "kısa net ton",
        "detaylı açıklayıcı ton"
    ]
    style = random.choice(styles)

    prompt = f"""
{SYSTEM_PROMPT_MANAGER_CHAT}

Cevabı şu üslupta yaz: {style}

Kullanıcı mesajı:
{message}
"""

    return call_openrouter(SYSTEM_PROMPT_MANAGER_CHAT, prompt)


# ----------------------------------------
#  CHAT GEÇMİŞİ ile KONUŞMA
# ----------------------------------------
def call_openrouter_chat(system_prompt: str, history: list, new_message: str):
    """
    history örneği:
    [
        {"role": "user", "content": "Merhaba"},
        {"role": "assistant", "content": "Merhaba! Nasıl yardımcı olabilirim?"}
    ]
    """
    messages = [{"role": "system", "content": system_prompt}]

    # Geçmiş sohbeti ekle
    for msg in history:
        messages.append({"role": msg["role"], "content": msg["content"]})

    # Yeni mesaj
    messages.append({"role": "user", "content": new_message})

    response = requests.post(
        OPENROUTER_URL,
        headers={
            "Authorization": f"Bearer {OPENROUTER_API_KEY}",
            "Content-Type": "application/json",
        },
        json={
            "model": "deepseek/deepseek-chat",
            "messages": messages
        }
    )

    data = response.json()

    if "choices" not in data:
        print("OPENROUTER ERROR:", data)
        return "⚠️ Sohbet yanıtı üretilemedi."

    return data["choices"][0]["message"]["content"]
