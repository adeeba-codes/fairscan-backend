from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
import os
import logging

# ------------------- Logging Setup -------------------
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

load_dotenv()

app = FastAPI(
    title="FairScan AI API",
    description="Bias detection API powered by Gemini",
    version="1.0.0"
)

# ------------------- CORS -------------------
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],                    # ← Temporarily allow all (change later)
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ------------------- Import Routers Safely -------------------
try:
    from routes.analyze import router as analyze_router
    app.include_router(analyze_router, tags=["Analysis"])
    logger.info("✅ Successfully loaded analyze_router")
except Exception as e:
    logger.error(f"❌ Failed to import/load analyze_router: {e}", exc_info=True)

try:
    from routes.reports import router as reports_router
    app.include_router(reports_router, tags=["Reports"])
    logger.info("✅ Successfully loaded reports_router")
except Exception as e:
    logger.error(f"❌ Failed to import/load reports_router: {e}", exc_info=True)

# ------------------- Basic Routes -------------------
@app.get("/")
async def root():
    return {"status": "FairScan AI backend is running ✅"}

@app.get("/health")
async def health():
    return {"status": "healthy"}