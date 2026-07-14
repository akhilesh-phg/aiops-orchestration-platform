from pydantic import BaseModel, ConfigDict, Field


class ClassifyRequest(BaseModel):
    model_config = ConfigDict(strict=True)

    content: str = Field(min_length=1, max_length=100_000)


class PIIEntityResponse(BaseModel):
    entity_type: str
    start: int
    end: int
    score: float


class ClassificationResponse(BaseModel):
    classification: str
    confidence: float
    tags: list[str]
    pii_detected: bool
    pii_entities: list[PIIEntityResponse]
    penalty: float


class MaskPIIRequest(BaseModel):
    model_config = ConfigDict(strict=True)

    content: str = Field(min_length=1, max_length=100_000)


class MaskPIIResponse(BaseModel):
    masked_content: str
    entities_found: int
    entities: list[PIIEntityResponse]
