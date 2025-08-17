from pydantic import BaseModel, model_validator
from typing import List, Optional

class TargetIn(BaseModel):
    name: str
    country: str
    notes: Optional[str] = None
    # is_completed: bool = False

class MissionCreate(BaseModel):
    targets: List[TargetIn]
    # is_completed: bool = False

    @model_validator(mode="after")
    def check_targets(cls, values):
        targets = values.targets
        if not (1 <= len(targets) <= 3):
            raise ValueError("A mission must have between 1 and 3 targets")
        return values

class MissionAssign(BaseModel):
    cat_id: int

class TargetUpdate(BaseModel):
    notes: Optional[str] = None
    is_completed: Optional[bool] = None


class MissionOut(BaseModel):
        id: int
        cat_id: Optional[int] = None
        is_completed: bool
        class Config:
             from_attributes = True

class TargetOut(BaseModel):
    id: int
    mission_id: int
    name: str
    country: str
    notes: Optional[str] = None
    is_completed: bool
    class Config:
         from_attributes = True






