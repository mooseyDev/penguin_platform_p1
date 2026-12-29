from typing import Literal
from pydantic import BaseModel, Field

class Penguin(BaseModel):
    record_id: str
    species: Literal["Adelie", "Chinstrap", "Gentoo"]
    island: Literal["Biscoe", "Dream", "Torgersen"]
    bill_length_mm: float | None = Field(default=None, gt=20,lt=80)
    bill_depth_mm: float | None = Field(default=None, gt=10, lt=30)
    flipper_length_mm: float | None = Field(default=None, gt=150, lt=250)
    body_mass_g: float | None = Field(default=None, gt=2000, lt=8000)
    sex: Literal["Male", "Female"] | None = None

class Batch(BaseModel):
    batch_id: str
    rows: list[dict]