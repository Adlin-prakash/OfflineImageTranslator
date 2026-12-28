from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.api.routes.translator import router as translator_router


app = FastAPI(
    title="Offline Image Translator",
    version="1.0.0",
)


# ============================================================
# CORS
# ============================================================

app.add_middleware(
    CORSMiddleware,

    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],

    allow_credentials=True,

    allow_methods=["*"],

    allow_headers=["*"],
)


# ============================================================
# Static output images
# ============================================================

app.mount(
    "/outputs",
    StaticFiles(directory="outputs"),
    name="outputs",
)


# ============================================================
# API routes
# ============================================================

app.include_router(
    translator_router,
)


@app.get("/")
def root():
    return {
        "success": True,
        "message": "Offline Image Translator API is running",
    }