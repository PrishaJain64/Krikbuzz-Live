
from typing import Literal

from pydantic import BaseModel


PredictionBucket = Literal[
    "0-5",
    "6-10",
    "11-15",
    "16-20",
    "21-25",
    "26+",
]


class PredictionRequest(BaseModel):
    innings: int
    over: int
    bucket: PredictionBucket
