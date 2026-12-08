
from enum import Enum

from pydantic import BaseModel


class SearchMode(str, Enum):
    KEYWORD = "keyword"
    SEMANTIC = "semantic"
    HYBRID = "hybrid"


class Source(str, Enum):
    POLICY = "policy"
    PRODUCT = "product"


class SearchHit(BaseModel):
    source: str
    title: str
    content: str
    score: float