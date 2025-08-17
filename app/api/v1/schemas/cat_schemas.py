from pydantic import BaseModel, Field

class CatBase(BaseModel):
    name: str
    years_of_experience: int = Field(ge=0, le=60)
    breed: str
    salary: int = Field(ge=0)

class CatCreate(CatBase):
    pass

class CatUpdate(BaseModel):
    salary: int = Field(ge=0)

class CatOut(CatBase):
    id: int
    class Config:
        from_attributes = True


