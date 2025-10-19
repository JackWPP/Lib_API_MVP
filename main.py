from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from pydantic import BaseModel
from typing import Optional, List
import sqlite3
import logging
from datetime import datetime
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

from models import IntelData, IntelResponse, IntelRecord, IntelListResponse, SummaryResponse, SummaryStats
from database import get_connection, init_database

# Initialize logging
log_level = os.getenv("LOG_LEVEL", "INFO")
logging.basicConfig(level=getattr(logging, log_level.upper()))
logger = logging.getLogger(__name__)

# Application configuration
HOST = os.getenv("HOST", "0.0.0.0")
PORT = int(os.getenv("PORT", "8000"))
DB_PATH = os.getenv("DB_PATH", "scoutmind.db")
CORS_ORIGINS = os.getenv("CORS_ORIGINS", "*").split(",") if os.getenv("CORS_ORIGINS") else ["*"]

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager"""
    # Startup
    logger.info(f"Starting Librarian API on {HOST}:{PORT}")
    logger.info(f"Database path: {DB_PATH}")
    logger.info("Authentication: Disabled")

    try:
        init_database()
        logger.info("Application startup completed successfully")
    except Exception as e:
        logger.error(f"Startup failed: {e}")
        raise

    yield

    # Shutdown (if needed)
    logger.info("Application shutdown")

# Initialize FastAPI app
app = FastAPI(
    title="Librarian Intelligence API",
    description="Intelligence storage and query system for AI agents (No Authentication)",
    version="1.0.0",
    lifespan=lifespan
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.post("/api/intel", response_model=IntelResponse)
async def create_intel(intel_data: IntelData):
    """
    Submit intelligence data from Scout agent

    Accepts structured intelligence data and stores it in the database.
    No authentication required.
    """
    try:
        conn = get_connection()
        cursor = conn.cursor()

        # Insert intelligence data
        cursor.execute("""
        INSERT INTO intel_logs (date, competitor, product, event_type, sentiment, description, source)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            intel_data.date,
            intel_data.competitor,
            intel_data.product,
            intel_data.event_type,
            intel_data.sentiment,
            intel_data.description,
            intel_data.source
        ))

        intel_id = cursor.lastrowid
        conn.commit()
        conn.close()

        logger.info(f"Intelligence data saved with ID: {intel_id}")

        return IntelResponse(status="ok", id=intel_id)

    except sqlite3.Error as e:
        logger.error(f"Database error: {e}")
        raise HTTPException(status_code=500, detail="Database error occurred")
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

@app.get("/api/intel", response_model=IntelListResponse)
async def get_intel(
    competitor: Optional[str] = Query(None, description="Filter by competitor"),
    event_type: Optional[str] = Query(None, description="Filter by event type"),
    sentiment: Optional[str] = Query(None, description="Filter by sentiment"),
    date_start: Optional[str] = Query(None, description="Start date (YYYY-MM-DD)"),
    date_end: Optional[str] = Query(None, description="End date (YYYY-MM-DD)")
):
    """
    Query intelligence data with optional filters

    Used by Strategist agent to retrieve filtered intelligence data.
    No authentication required.
    """
    try:
        conn = get_connection()
        cursor = conn.cursor()

        # Build query with optional filters
        query = "SELECT * FROM intel_logs WHERE 1=1"
        params = []

        if competitor:
            query += " AND competitor = ?"
            params.append(competitor)

        if event_type:
            query += " AND event_type = ?"
            params.append(event_type)

        if sentiment:
            query += " AND sentiment = ?"
            params.append(sentiment)

        if date_start:
            query += " AND date >= ?"
            params.append(date_start)

        if date_end:
            query += " AND date <= ?"
            params.append(date_end)

        query += " ORDER BY date DESC, id DESC"

        cursor.execute(query, params)
        rows = cursor.fetchall()

        # Get column names
        cursor.execute("PRAGMA table_info(intel_logs)")
        columns = [column[1] for column in cursor.fetchall()]

        # Convert to list of IntelRecord
        intel_records = []
        for row in rows:
            record_dict = dict(zip(columns, row))
            intel_records.append(IntelRecord(**record_dict))

        conn.close()

        return IntelListResponse(count=len(intel_records), data=intel_records)

    except sqlite3.Error as e:
        logger.error(f"Database error: {e}")
        raise HTTPException(status_code=500, detail="Database error occurred")
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

@app.get("/api/summary", response_model=SummaryResponse)
async def get_summary():
    """
    Get summary statistics of intelligence data

    Returns aggregated statistics including competitor counts and sentiment distributions.
    No authentication required.
    """
    try:
        conn = get_connection()
        cursor = conn.cursor()

        # Get total records
        cursor.execute("SELECT COUNT(*) FROM intel_logs")
        total_records = cursor.fetchone()[0]

        # Get competitor statistics
        cursor.execute("""
        SELECT
            competitor,
            COUNT(*) as total_count,
            sentiment,
            event_type
        FROM intel_logs
        GROUP BY competitor, sentiment, event_type
        ORDER BY competitor
        """)

        # Process competitor data
        competitor_stats = {}
        for row in cursor.fetchall():
            competitor, count, sentiment, event_type = row
            if competitor not in competitor_stats:
                competitor_stats[competitor] = {
                    "sentiment_distribution": {},
                    "event_type_distribution": {},
                    "total_count": 0
                }

            competitor_stats[competitor]["sentiment_distribution"][sentiment] = \
                competitor_stats[competitor]["sentiment_distribution"].get(sentiment, 0) + count
            competitor_stats[competitor]["event_type_distribution"][event_type] = \
                competitor_stats[competitor]["event_type_distribution"].get(event_type, 0) + count
            competitor_stats[competitor]["total_count"] += count

        # Get overall distributions
        cursor.execute("SELECT sentiment, COUNT(*) FROM intel_logs GROUP BY sentiment")
        overall_sentiment = dict(cursor.fetchall())

        cursor.execute("SELECT event_type, COUNT(*) FROM intel_logs GROUP BY event_type")
        overall_event_types = dict(cursor.fetchall())

        conn.close()

        # Build response
        competitors = []
        for competitor, stats in competitor_stats.items():
            competitors.append(SummaryStats(
                competitor=competitor,
                total_count=stats["total_count"],
                sentiment_distribution=stats["sentiment_distribution"],
                event_type_distribution=stats["event_type_distribution"]
            ))

        return SummaryResponse(
            total_records=total_records,
            competitors=competitors,
            overall_sentiment_distribution=overall_sentiment,
            overall_event_type_distribution=overall_event_types
        )

    except sqlite3.Error as e:
        logger.error(f"Database error: {e}")
        raise HTTPException(status_code=500, detail="Database error occurred")
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "message": "Librarian API is running"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host=HOST, port=PORT, log_level=log_level.lower())