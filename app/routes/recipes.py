from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Optional
from sqlalchemy.orm import joinedload
from ..database import SessionLocal
from ..models import Recipe, Ingredient, Category

router = APIRouter()

class RecipeCreate(BaseModel):
    name: str
    description: Optional[str] = ""
    steps: Optional[str] = ""
    prep_time: Optional[int] = 0
    cook_time: Optional[int] = 0
    servings: Optional[int] = 1
    difficulty: Optional[str] = "Medium"
    category_id: Optional[str] = None
    ingredient_ids: Optional[List[str]] = []
    image: Optional[str] = None

def recipe_to_dict(r):
    return {
        "id": r.id,
        "name": r.name,
        "description": r.description,
        "steps": r.steps,
        "prep_time": r.prep_time,
        "cook_time": r.cook_time,
        "servings": r.servings,
        "difficulty": r.difficulty,
        "rating": r.rating,
        "image": r.image,
        "category": r.category.name if r.category else None,
        "category_id": r.category_id,
        "ingredients": [{"id": i.id, "name": i.name, "unit": i.unit} for i in r.ingredients],
        "created_at": str(r.created_at)
    }

def get_recipes_query(db):
    return db.query(Recipe).options(
        joinedload(Recipe.category),
        joinedload(Recipe.ingredients)
    )

@router.get("/recipes/search/by-ingredients")
def search_by_ingredients(ingredients: str = ""):
    ing_list = [i.strip().lower() for i in ingredients.split(",") if i.strip()]
    if not ing_list:
        return []
    with SessionLocal() as db:
        all_recipes = get_recipes_query(db).all()
        results = []
        for recipe in all_recipes:
            recipe_ings = [i.name.lower() for i in recipe.ingredients]
            matches = sum(1 for ing in ing_list if any(ing in r for r in recipe_ings))
            if matches > 0:
                d = recipe_to_dict(recipe)
                d["match_score"] = matches
                d["match_percent"] = round(matches / len(ing_list) * 100)
                results.append(d)
        results.sort(key=lambda x: x["match_score"], reverse=True)
        return results

@router.get("/recipes")
def get_recipes(search: str = "", category_id: str = "", difficulty: str = ""):
    with SessionLocal() as db:
        q = get_recipes_query(db)
        if search:
            q = q.filter(Recipe.name.contains(search))
        if category_id:
            q = q.filter(Recipe.category_id == category_id)
        if difficulty:
            q = q.filter(Recipe.difficulty == difficulty)
        recipes = q.all()
        return [recipe_to_dict(r) for r in recipes]

@router.get("/recipes/{recipe_id}")
def get_recipe(recipe_id: str):
    with SessionLocal() as db:
        recipe = get_recipes_query(db).filter(Recipe.id == recipe_id).first()
        if not recipe:
            raise HTTPException(status_code=404, detail="Recipe not found")
        return recipe_to_dict(recipe)

@router.post("/recipes")
def create_recipe(data: RecipeCreate):
    with SessionLocal() as db:
        recipe = Recipe(
            name=data.name,
            description=data.description,
            steps=data.steps,
            prep_time=data.prep_time,
            cook_time=data.cook_time,
            servings=data.servings,
            difficulty=data.difficulty,
            category_id=data.category_id,
            image=data.image
        )
        for ing_id in data.ingredient_ids:
            ing = db.query(Ingredient).filter(Ingredient.id == ing_id).first()
            if ing:
                recipe.ingredients.append(ing)
        db.add(recipe)
        db.commit()
        recipe = get_recipes_query(db).filter(Recipe.id == recipe.id).first()
        return recipe_to_dict(recipe)

@router.delete("/recipes/{recipe_id}")
def delete_recipe(recipe_id: str):
    with SessionLocal() as db:
        recipe = db.query(Recipe).filter(Recipe.id == recipe_id).first()
        if not recipe:
            raise HTTPException(status_code=404, detail="Recipe not found")
        db.delete(recipe)
        db.commit()
        return {"status": "deleted"}

@router.put("/recipes/{recipe_id}/rate")
def rate_recipe(recipe_id: str, rating: int):
    with SessionLocal() as db:
        recipe = db.query(Recipe).filter(Recipe.id == recipe_id).first()
        if not recipe:
            raise HTTPException(status_code=404, detail="Recipe not found")
        recipe.rating = rating
        db.commit()
        return {"status": "rated", "rating": rating}
