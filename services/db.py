import os
import firebase_admin
from firebase_admin import credentials, firestore

db = None


def init_firestore():
    global db

    # Eğer Firebase daha önce initialize edildiyse tekrar etme
    if firebase_admin._apps:
        db = firestore.client()
        return db

    project_id = os.getenv("FIREBASE_PROJECT_ID")
    client_email = os.getenv("FIREBASE_CLIENT_EMAIL")
    private_key = os.getenv("FIREBASE_PRIVATE_KEY")

    # 🔴 Render veya localde Firebase env yoksa SERVİS ÇÖKMESİN
    if not project_id or not client_email or not private_key:
        print("⚠️ Firebase environment variables not found. Firestore disabled.")
        return None

    cred = credentials.Certificate({
        "type": "service_account",
        "project_id": project_id,
        "client_email": client_email,
        "private_key": private_key.replace("\\n", "\n"),
        "token_uri": "https://oauth2.googleapis.com/token",
    })

    firebase_admin.initialize_app(cred)
    db = firestore.client()
    return db


# 🔥 Uygulama ayağa kalkarken çalışır
db = init_firestore()
