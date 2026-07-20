"""
MITRE ATT&CK Mapper - API endpoints.
"""
from fastapi import APIRouter
from sqlalchemy.orm import Session
from fastapi import Depends

from app.database import get_db
from app.models import Threat
from app.mitre.mapper import all_techniques, map_text_to_techniques, build_heatmap

router = APIRouter(prefix="/mitre", tags=["MITRE ATT&CK Mapper"])


@router.get("/techniques")
def get_all_techniques():
    return {"techniques": all_techniques()}


@router.get("/map")
def map_text(text: str):
    return {"matches": map_text_to_techniques(text)}


@router.get("/heatmap")
def get_heatmap(db: Session = Depends(get_db)):
    threats = db.query(Threat).all()
    technique_lists = [t.mitre_techniques or [] for t in threats]
    return {"heatmap": build_heatmap(technique_lists)}