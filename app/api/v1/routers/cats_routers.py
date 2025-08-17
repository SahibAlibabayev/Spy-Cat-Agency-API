from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import select, delete, update
from typing import List

from app.api.deps import get_db, get_current_user
from app.api.v1.schemas.cat_schemas import CatCreate, CatUpdate, CatOut
from app.models.cat_model import Cat
from app.services.catapi_services import validate_breed

router = APIRouter(prefix="/cats", tags=["Cats"])

@router.post("", response_model=CatOut, status_code=status.HTTP_201_CREATED)
async def create_cat(data: CatCreate, db: Session = Depends(get_db), user = Depends(get_current_user)):
    if not await validate_breed(data.breed):
        raise HTTPException(status_code=400, detail="Invalid Breed per TheCatAPI!")    
    cat = Cat(**data.model_dump())
    db.add(cat)
    db.commit()
    db.refresh(cat)
    return cat

@router.get("", response_model=List[CatOut])
def list_cats(db: Session = Depends(get_db),user = Depends(get_current_user)):
    return list(db.scalars(select(Cat)))

@router.get("/{cat_id}",response_model=CatOut)
def get_cat(cat_id:int, db: Session = Depends(get_db), user = Depends(get_current_user)):
    cat = db.get(Cat, cat_id)
    if not cat:
        raise HTTPException(status_code=404, detail="Cat Not Found!")
    return cat

@router.patch("/{cat_id}", response_model=CatOut)
def update_cat(cat_id: int, data: CatUpdate, db: Session = Depends(get_db),user = Depends(get_current_user)):
    cat = db.get(Cat, cat_id)
    if not cat:
        raise HTTPException(status_code=404, detail="Cat Not Found!")
    cat.salary = data.salary
    db.add(cat)
    db.commit()
    db.refresh(cat)
    return cat

@router.delete("/{cat_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_cat(cat_id: int, db: Session = Depends(get_db), user = Depends(get_current_user)):
    cat = db.get(Cat, cat_id)
    if not cat:
        raise HTTPException(status_code=404, detail="Cat Not Found!")
    db.delete(cat)
    db.commit()
    return None