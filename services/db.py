import firebase_admin
from firebase_admin import credentials, firestore
import os

# Firebase servis kimliği (JSON) - projene göre ayarlanacak
cred = credentials.Certificate("serviceAccountKey.json")

firebase_admin.initialize_app(cred)

db = firestore.client()
