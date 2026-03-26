from fastapi import APIRouter, HTTPException
from sqlalchemy.orm import joinedload
from ..database import SessionLocal
from ..models import Favourite, Recipe
from .recipes import recipe_to_dict

router = APIRouter()


@router.get("/favourites")
def get_favourites():
    db = SessionLocal()
    favs = db.query(Favourite).options(
        joinedload(Favourite.recipe).joinedload(Recipe.category),
        joinedload(Favourite.recipe).joinedload(Recipe.ingredients)
    ).all()
    result = [{"id": f.id, "recipe": recipe_to_dict(f.recipe)} for f in favs if f.recipe]
    db.close()
    return result


@router.post("/favourites/{recipe_id}")
def add_favourite(recipe_id: str):
    db = SessionLocal()
    recipe = db.query(Recipe).filter(Recipe.id == recipe_id).first()
    if not recipe:
        db.close()
        raise HTTPException(status_code=404, detail="Recipe not found")
    existing = db.query(Favourite).filter(Favourite.recipe_id == recipe_id).first()
    if existing:
        db.close()
        return {"status": "already in favourites"}
    fav = Favourite(recipe_id=recipe_id)
    db.add(fav)
    db.commit()
    db.close()
    return {"status": "added to favourites"}


@router.delete("/favourites/{recipe_id}")
def remove_favourite(recipe_id: str):
    db = SessionLocal()
    fav = db.query(Favourite).filter(Favourite.recipe_id == recipe_id).first()
    if not fav:
        db.close()
        raise HTTPException(status_code=404, detail="Not in favourites")
    db.delete(fav)
    db.commit()
    db.close()
    return {"status": "removed from favourites"}