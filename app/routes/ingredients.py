from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional
from ..database import SessionLocal
from ..models import Ingredient

router = APIRouter()

class IngredientCreate(BaseModel):
    name: str
    unit: Optional[str] = ""

@router.get("/ingredients")
def get_ingredients(search: str = ""):
    with SessionLocal() as db:
        q = db.query(Ingredient)
        if search:
            q = q.filter(Ingredient.name.contains(search))
        ingredients = q.all()
        return [{"id": i.id, "name": i.name, "unit": i.unit} for i in ingredients]

@router.post("/ingredients")
def create_ingredient(data: IngredientCreate):
    with SessionLocal() as db:
        existing = db.query(Ingredient).filter(Ingredient.name == data.name).first()
        if existing:
            raise HTTPException(status_code=400, detail="Ingredient already exists")
        ing = Ingredient(name=data.name, unit=data.unit)
        db.add(ing)
        db.commit()
        db.refresh(ing)
        return {"id": ing.id, "name": ing.name, "unit": ing.unit}

@router.delete("/ingredients/{ingredient_id}")
def delete_ingredient(ingredient_id: str):
    with SessionLocal() as db:
        ing = db.query(Ingredient).filter(Ingredient.id == ingredient_id).first()
        if not ing:
            raise HTTPException(status_code=404, detail="Ingredient not found")
        db.delete(ing)
        db.commit()
        return {"status": "deleted"}