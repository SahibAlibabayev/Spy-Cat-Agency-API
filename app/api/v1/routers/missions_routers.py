from fastapi import APIRouter, Depends,  HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import select
from typing import List

from app.api.deps import get_db, get_current_user
from app.api.v1.schemas.mission_schemas import MissionCreate, MissionOut, MissionAssign, TargetUpdate, TargetOut
from app.models.mission_model import Mission
from app.models.target_model import Target
from app.models.cat_model import Cat

router = APIRouter(prefix="/missions", tags=["Missions"])

@router.post("", response_model=MissionOut, status_code=status.HTTP_201_CREATED)
def create_mission(data: MissionCreate, db: Session = Depends(get_db), user = Depends(get_current_user)):
    mission = Mission()
    db.add(mission)
    db.flush()
    if not (1 <= len(data.targets) <= 3):
        raise HTTPException(status_code=400, detail="A Mission Must Have 1-3 Targets!")
    for t in data.targets:
        db.add(Target(
            mission_id=mission.id,
            name=t.name, 
            country=t.country,
            notes=t.notes,
            # is_completed=t.is_completed
    ))    
    db.commit()
    db.refresh(mission)
    return mission

@router.delete("/{mission_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_mission(mission_id: int, db: Session = Depends(get_db), user = Depends(get_current_user)):
    mission = db.get(Mission,mission_id)
    if not mission:
        raise HTTPException(status_code=404, detail="Mission Not Found!")
    if mission.cat_id is not None:
        raise HTTPException(status_code=400, detail="Mission Assigned to a Cat Cannot Be Deleted!")
    db.delete(mission)
    db.commit()
    return None

@router.post("/{mission_id}/assign",response_model=MissionOut)
def assign_cat(mission_id: int, data: MissionAssign, db: Session = Depends(get_db), user = Depends(get_current_user)):
    mission = db.get(Mission, mission_id)
    if not mission:
        raise HTTPException(status_code=404, detail="Mission Not Found!")    
    cat = db.get(Cat, data.cat_id)
    if not cat:
        raise HTTPException(status_code=404, detail="Can Not Found!")
    other = db.scalar(select(Mission).where(Mission.cat_id==cat.id,Mission.is_completed==False))
    if other and other.id != mission.id:
        raise HTTPException(status_code=400, detail="Cat Already Has an Active Mission!")
    mission.cat_id = cat.id
    db.add(mission)
    db.commit()
    db.refresh(mission)
    return mission

@router.get("", response_model=List[MissionOut])
def list_missions(db: Session = Depends(get_db), user = Depends(get_current_user)):
    return list(db.scalars(select(Mission)))

@router.get("/{mission_id}", response_model=MissionOut)
def get_mission(mission_id: int, db: Session = Depends(get_db), user = Depends(get_current_user)):
    mission = db.get(Mission,mission_id)
    if not mission:
        raise HTTPException(status_code=404, detail="Mission Not Found!")
    return mission

@router.get("/{mission_id}/targets", response_model=List[TargetOut])
def list_targets(mission_id: int, db: Session = Depends(get_db), user = Depends(get_current_user)):
    mission = db.get(Mission,mission_id)
    if not mission:
        raise HTTPException(status_code=404, detail="Mission Not Found!")
    return list(db.scalars(select(Target).where(Target.mission_id==mission_id)))

@router.patch("/{mission_id}/targets/{target_id}", response_model=TargetOut)
def update_target(mission_id: int, target_id: int, data: TargetUpdate, db: Session = Depends(get_db), user = Depends(get_current_user)):
    mission = db.get(Mission, mission_id)
    if not mission:
        raise HTTPException(status_code=404, detail="Mission Not Found!")
    
    if mission.cat_id is None:
        raise HTTPException(status_code=400, detail="Cannot update targets before assigning a Cat to the Mission!")
    
    target = db.get(Target, target_id)
    if not target or target.mission_id != mission.id:
        raise HTTPException(status_code=404, detail="Target Not Found!")
    
    if mission.is_completed or target.is_completed:
        raise HTTPException(status_code=400, detail="Notes/target Cannot Be Updated Because Mission or Target is Completed!")
    
    if data.notes is not None:
        target.notes = data.notes
    if data.is_completed is not None:
        target.is_completed = data.is_completed
    
    db.add(target)
    db.commit()
    db.refresh(target)

    targets = list(db.scalars(select(Target).where(Target.mission_id == mission.id)))
    if mission.cat_id is not None and all(t.is_completed for t in targets):
        mission.is_completed = True
        db.add(mission)
        db.commit()
    
    return target










