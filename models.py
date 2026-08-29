from sqlalchemy import Column, Integer, String, Float, DateTime, Boolean
from datetime import datetime
from db import Base


class UsageLog(Base):
    __tablename__ = "usage_logs"

    id = Column(Integer, primary_key=True, index=True)
    endpoint = Column(String)              # "chat" ya "chat-stream"
    message = Column(String)               # user ka query (chhota preview)
    input_tokens = Column(Integer, default=0)
    output_tokens = Column(Integer, default=0)
    is_estimated = Column(Boolean, default=False)  # True = approx tokens (stream ke liye)
    response_time_ms = Column(Float)
    estimated_cost_usd = Column(Float)
    created_at = Column(DateTime, default=datetime.utcnow)
