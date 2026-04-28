from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
import os

from routes.analyze import router as analyze_router
from routes.reports import router as reports_router

load_dotenv()

app = FastAPI(
    title="FairScan AI API",
    description="Bias detection API powered by Gemini",
    version="1.0.0"
)

# CORS — allow frontend to talk to backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        os.getenv("FRONTEND_URL", "https://fairscanai.lovable.app/"),
        "https://your-netlify-app.netlify.app"  # add after deploy
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)

app.include_router(analyze_router, tags=["Analysis"])
app.include_router(reports_router, tags=["Reports"])

@app.get("/")
async def root():
    return {"status": "FairScan AI backend is running ✅"}

@app.get("/health")
async def health():
    return {"status": "healthy"}