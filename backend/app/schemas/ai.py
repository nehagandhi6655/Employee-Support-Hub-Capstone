from pydantic import BaseModel, Field


class AIQuestion(BaseModel):
    question: str = Field(
        min_length=3,
        max_length=1000,
        description="Employee question about company policies",
    )


class AISource(BaseModel):
    document: str
    section: str
    page: int | None = None
    source: str


class AIAnswer(BaseModel):
    answer: str
    sources: list[AISource] = Field(default_factory=list)
    supported: bool
