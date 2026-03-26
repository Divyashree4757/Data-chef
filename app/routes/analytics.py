from fastapi import APIRouter
from sqlalchemy.orm import joinedload
from ..database import SessionLocal
from ..models import Recipe, Ingredient, Category, Favourite

router = APIRouter()


@router.get("/analytics")
def get_analytics():
    db = SessionLocal()
    recipes = db.query(Recipe).options(
        joinedload(Recipe.category),
        joinedload(Recipe.ingredients)
    ).all()
    ings = db.query(Ingredient).all()
    cats = db.query(Category).all()
    favs = db.query(Favourite).all()

    diff_counts = {"Easy": 0, "Medium": 0, "Hard": 0}
    for r in recipes:
        if r.difficulty in diff_counts:
            diff_counts[r.difficulty] += 1

    cat_counts = {}
    for r in recipes:
        if r.category:
            cat_counts[r.category.name] = cat_counts.get(r.category.name, 0) + 1

    top_rated = sorted(recipes, key=lambda r: r.rating or 0, reverse=True)[:5]

    ing_usage = {}
    for r in recipes:
        for i in r.ingredients:
            ing_usage[i.name] = ing_usage.get(i.name, 0) + 1
    top_ings = sorted(ing_usage.items(), key=lambda x: x[1], reverse=True)[:5]

    db.close()

    return {
        "overview": {
            "total_recipes": len(recipes),
            "total_ingredients": len(ings),
            "total_categories": len(cats),
            "total_favourites": len(favs)
        },
        "difficulty_breakdown": diff_counts,
        "category_breakdown": cat_counts,
        "top_rated_recipes": [{"name": r.name, "rating": r.rating} for r in top_rated],
        "most_used_ingredients": [{"name": n, "count": c} for n, c in top_ings],
        "avg_rating": round(sum(r.rating or 0 for r in recipes) / len(recipes), 1) if recipes else 0,
        "avg_cook_time": round(sum((r.cook_time or 0) for r in recipes) / len(recipes)) if recipes else 0
    }