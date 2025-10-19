from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime

class IntelData(BaseModel):
    """Pydantic model for intelligence data validation"""
    date: str = Field(..., description="Event date in YYYY-MM-DD format")
    competitor: str = Field(..., description="Competitor name")
    product: Optional[str] = Field(None, description="Product name (optional)")
    event_type: str = Field(..., description="Event type (e.g., price_change)")
    sentiment: str = Field(..., description="Sentiment label (正面/中性/负面)")
    description: str = Field(..., description="Brief description of intelligence")
    source: str = Field(..., description="Source link or website name")

    class Config:
        json_schema_extra = {
            "example": {
                "date": "2025-10-18",
                "competitor": "CompetitorX",
                "product": "X-Pro",
                "event_type": "price_change",
                "sentiment": "中性",
                "description": "X-Pro降价15%，现售价499元",
                "source": "https://example.com/news/123"
            }
        }

class IntelResponse(BaseModel):
    """Response model for successful data submission"""
    status: str = "ok"
    id: int

class IntelFilter(BaseModel):
    """Model for filtering intelligence data"""
    competitor: Optional[str] = None
    event_type: Optional[str] = None
    sentiment: Optional[str] = None
    date_start: Optional[str] = None
    date_end: Optional[str] = None

class IntelRecord(BaseModel):
    """Model for individual intelligence record"""
    id: int
    date: str
    competitor: str
    product: Optional[str]
    event_type: str
    sentiment: str
    description: str
    source: str

class IntelListResponse(BaseModel):
    """Response model for intelligence list"""
    count: int
    data: list[IntelRecord]

class SummaryStats(BaseModel):
    """Model for summary statistics"""
    competitor: str
    total_count: int
    sentiment_distribution: dict
    event_type_distribution: dict

class SummaryResponse(BaseModel):
    """Response model for summary endpoint"""
    total_records: int
    competitors: list[SummaryStats]
    overall_sentiment_distribution: dict
    overall_event_type_distribution: dict