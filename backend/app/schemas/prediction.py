from typing import Literal

from pydantic import BaseModel


PredictionBucket = Literal[
    "0-5",
    "6-10",
    "11+",
]


class PredictionRequest(BaseModel):
    innings: int
    over: int
    bucket: PredictionBucket