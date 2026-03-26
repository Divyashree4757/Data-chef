from fastapi import APIRouter
from pydantic import BaseModel
from typing import Optional
from ..database import SessionLocal
from ..models import Recipe
from groq import Groq
import os
from dotenv import load_dotenv

load_dotenv()
router = APIRouter()
client = Groq(api_key=os.getenv("GROQ_API_KEY"))


class MealPlanRequest(BaseModel):
    days: int = 7
    dietary: Optional[str] = ""
    cuisine_preference: Optional[str] = ""


@router.post("/meal-planner")
def generate_meal_plan(req: MealPlanRequest):
    db = SessionLocal()
    recipes = db.query(Recipe).all()
    db.close()
    recipe_names = [r.name for r in recipes]

    prompt = f"Create a {req.days}-day meal plan."
    if req.dietary:
        prompt += f" Dietary: {req.dietary}."
    if req.cuisine_preference:
        prompt += f" Cuisine: {req.cuisine_preference}."
    if recipe_names:
        prompt += f" Use these recipes where possible: {recipe_names}"

    response = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[
            {
                "role": "system",
                "content": f"You are a meal planning expert. Create a structured meal plan with Breakfast, Lunch, and Dinner for each day. Format as:\nDay 1:\n  Breakfast: [meal]\n  Lunch: [meal]\n  Dinner: [meal]\nDay 2: ..."
            },
            {"role": "user", "content": prompt}
        ],
        max_tokens=600
    )
    return {
        "days": req.days,
        "dietary": req.dietary,
        "meal_plan": response.choices[0].message.content
    }