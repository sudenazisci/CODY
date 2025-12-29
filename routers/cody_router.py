from fastapi import APIRouter
from models.chat_schema import ManagerChatRequest
from models.project_schema import ProjectRequest
from google.cloud import firestore

from services.ai_service import (
    generate_project_json,
    generate_manager_chat_reply,
    call_openrouter_chat
)
from services.prompt_service import SYSTEM_PROMPT_MANAGER_CHAT

router = APIRouter(prefix="/cody", tags=["Cody AI Assistant"])


# ------------------------------------------------
# 1) PROJE OLUŞTURMA ENDPOINTİ
# ------------------------------------------------
@router.post("/generate-project")
async def generate_project_endpoint(req: ProjectRequest):
    """
    Kullanıcının mesajına göre proje taslağı oluşturan endpoint.
    Yalnızca JSON proje çıktısı beklenir.
    """
    result = generate_project_json(req.message)
    return {
        "success": True,
        "draftProject": result
    }


# ------------------------------------------------
# 2) MANAGER CHAT (Sohbet + Hafıza destekli)
# ------------------------------------------------
@router.post("/manager-chat")
async def manager_chat_endpoint(req: ManagerChatRequest):
    """
    Flutter → Backend → Firestore üzerinden hafızalı Chat sistemi.
    """

    from services.db import db  # Firestore bağlantısı

    chat_id = req.chat_session_id
    user_message = req.message

    # ------------------------------------
    # 1) Kullanıcı mesajını Firestore'a yaz
    # ------------------------------------
    db.collection("cody_chats") \
        .document(chat_id) \
        .collection("messages") \
        .add({
            "role": "user",
            "content": user_message,
            "timestamp": firestore.SERVER_TIMESTAMP
        })

    # ------------------------------------
    # 2) Firestore’dan tüm geçmişi çek (AI hafızası)
    # ------------------------------------
    history_docs = db.collection("cody_chats") \
        .document(chat_id) \
        .collection("messages") \
        .order_by("timestamp") \
        .stream()

    history = []
    for doc in history_docs:
        data = doc.to_dict()
        history.append({
            "role": data["role"],
            "content": data["content"]
        })

    # ------------------------------------
    # 3) OpenRouter’a geçmiş + yeni mesajla bağlam gönder
    # ------------------------------------
    ai_reply = call_openrouter_chat(
        system_prompt=SYSTEM_PROMPT_MANAGER_CHAT,
        history=history,
        new_message=user_message
    )

    # ------------------------------------
    # 4) AI cevabını Firestore'a yaz
    # ------------------------------------
    db.collection("cody_chats") \
        .document(chat_id) \
        .collection("messages") \
        .add({
            "role": "assistant",
            "content": ai_reply,
            "timestamp": firestore.SERVER_TIMESTAMP
        })

    # ------------------------------------
    # 5) Flutter cevabı direkt Firestore’dan okuyacak
    # ------------------------------------
    return {
        "success": True,
        "reply": ai_reply  # ÖRNEK için döndürüyoruz ama Flutter bunu kullanmıyor
    }