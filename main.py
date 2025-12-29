from fastapi import FastAPI

# 🔥 ROUTER IMPORTLARI
from routers.cody_router import router as cody_router
from routers.quiz_router import router as quiz_router

app = FastAPI(
    title="Codenity Cody AI Backend",
    version="1.0.0"
)

# 🔥 ROUTER'LARI EKLE
app.include_router(cody_router)
app.include_router(quiz_router)
