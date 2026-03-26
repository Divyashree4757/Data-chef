from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List
from sqlalchemy.orm import joinedload
from ..database import SessionLocal
from ..models import Recipe, Ingredient

router = APIRouter()


class ShoppingRequest(BaseModel):
    recipe_ids: List[str]
    servings_multiplier: float = 1.0


@router.post("/shopping-list")
def generate_shopping_list(data: ShoppingRequest):
    db = SessionLocal()
    shopping = {}
    recipes_included = []

    for recipe_id in data.recipe_ids:
        recipe = db.query(Recipe).options(
            joinedload(Recipe.ingredients)
        ).filter(Recipe.id == recipe_id).first()

        if recipe:
            recipes_included.append(recipe.name)
            for ing in recipe.ingredients:
                key = ing.name.lower()
                if key not in shopping:
                    shopping[key] = {
                        "name": ing.name,
                        "unit": ing.unit or "",
                        "recipes": []
                    }
                if recipe.name not in shopping[key]["recipes"]:
                    shopping[key]["recipes"].append(recipe.name)

    db.close()
    return {
        "shopping_list": list(shopping.values()),
        "total_items": len(shopping),
        "recipes_included": recipes_included
    }


@router.get("/shopping-list/recipe/{recipe_id}")
def shopping_for_recipe(recipe_id: str, servings: int = 1):
    db = SessionLocal()
    recipe = db.query(Recipe).options(
        joinedload(Recipe.ingredients)
    ).filter(Recipe.id == recipe_id).first()

    if not recipe:
        db.close()
        raise HTTPException(status_code=404, detail="Recipe not found")

    items = [{"name": i.name, "unit": i.unit or ""} for i in recipe.ingredients]
    name = recipe.name
    db.close()

    return {
        "recipe": name,
        "servings": servings,
        "shopping_list": items,
        "total_items": len(items)
    }