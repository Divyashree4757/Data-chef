from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional
from ..database import SessionLocal
from ..models import Category

router = APIRouter()

class CategoryCreate(BaseModel):
    name: str
    description: Optional[str] = ""

@router.get("/categories")
def get_categories():
    with SessionLocal() as db:
        cats = db.query(Category).all()
        return [{"id": c.id, "name": c.name, "description": c.description, "recipe_count": len(c.recipes)} for c in cats]

@router.post("/categories")
def create_category(data: CategoryCreate):
    with SessionLocal() as db:
        existing = db.query(Category).filter(Category.name == data.name).first()
        if existing:
            raise HTTPException(status_code=400, detail="Category already exists")
        cat = Category(name=data.name, description=data.description)
        db.add(cat)
        db.commit()
        db.refresh(cat)
        return {"id": cat.id, "name": cat.name, "description": cat.description}

@router.delete("/categories/{category_id}")
def delete_category(category_id: str):
    with SessionLocal() as db:
        cat = db.query(Category).filter(Category.id == category_id).first()
        if not cat:
            raise HTTPException(status_code=404, detail="Category not found")
        db.delete(cat)
        db.commit()
        return {"status": "deleted"}