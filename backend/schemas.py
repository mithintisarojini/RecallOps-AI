from pydantic import BaseModel, Field


class IncidentCreate(BaseModel):
    title: str = Field(min_length=3, max_length=200)
    service: str = Field(min_length=1, max_length=100)
    environment: str = Field(min_length=1, max_length=100)
    error_logs: str = Field(min_length=3, max_length=20000)
    description: str = Field(default="", max_length=5000)


class FeedbackCreate(BaseModel):
    actual_root_cause: str = Field(min_length=3, max_length=5000)
    successful_fix: str = Field(min_length=3, max_length=5000)
    failed_attempts: str = Field(default="", max_length=5000)
    verified: bool = False


class MemoryQuery(BaseModel):
    query: str = Field(min_length=3, max_length=5000)
