import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

load_dotenv()

app = FastAPI(title="CodeLens API", version="1.0.0")

# CORS — allow frontend origins
origins = [
    "http://localhost:3000",
    "http://localhost:4000",
    "https://codelens.anirudhdev.com",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Import and include routes
from routes.analyze import router as analyze_router

app.include_router(analyze_router, prefix="/api")


@app.get("/health")
async def health():
    return {"status": "ok", "service": "codelens-api"}
