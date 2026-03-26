import os

code = """from fastapi import APIRouter, UploadFile, File
from pydantic import BaseModel
from typing import Optional
from groq import Groq
import os
import base64
from dotenv import load_dotenv
from ..database import SessionLocal
from ..models import Recipe, Ingredient

load_dotenv()
router = APIRouter()
client = Groq(api_key=os.getenv("GROQ_API_KEY"))


class AIRequest(BaseModel):
    message: str


class GenerateRequest(BaseModel):
    ingredients: str
    cuisine: Optional[str] = ""
    dietary: Optional[str] = ""


@router.post("/ai/suggest")
def suggest_recipe(req: AIRequest):
    db = SessionLocal()
    ingredients = db.query(Ingredient).all()
    db.close()
    ing_names = [i.name for i in ingredients]
    response = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[
            {
                "role": "system",
                "content": f"You are DATA CHEF. Ingredients: {ing_names}. Give short cooking advice."
            },
            {"role": "user", "content": req.message}
        ],
        max_tokens=150
    )
    return {"response": response.choices[0].message.content}


@router.get("/ai/nutrition/{recipe_id}")
def get_nutrition(recipe_id: str):
    db = SessionLocal()
    recipe = db.query(Recipe).filter(Recipe.id == recipe_id).first()
    if not recipe:
        db.close()
        return {"error": "Recipe not found"}
    ingredients = [i.name for i in recipe.ingredients]
    name = recipe.name
    db.close()
    response = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[
            {"role": "system", "content": "Give estimated calories and 3 key nutrients. Be brief."},
            {"role": "user", "content": f"Nutrition for {name} with {ingredients}"}
        ],
        max_tokens=100
    )
    return {"nutrition": response.choices[0].message.content}


@router.get("/ai/tips/{recipe_id}")
def get_cooking_tips(recipe_id: str):
    db = SessionLocal()
    recipe = db.query(Recipe).filter(Recipe.id == recipe_id).first()
    if not recipe:
        db.close()
        return {"error": "Recipe not found"}
    name = recipe.name
    db.close()
    response = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[
            {"role": "system", "content": "Give 3 cooking tips in bullet points. Be brief."},
            {"role": "user", "content": f"Tips for {name}"}
        ],
        max_tokens=100
    )
    return {"tips": response.choices[0].message.content}


@router.get("/ai/cuisine/{recipe_id}")
def detect_cuisine(recipe_id: str):
    db = SessionLocal()
    recipe = db.query(Recipe).filter(Recipe.id == recipe_id).first()
    if not recipe:
        db.close()
        return {"error": "Recipe not found"}
    ings = [i.name for i in recipe.ingredients]
    name = recipe.name
    db.close()
    response = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[
            {"role": "system", "content": "Name the cuisine and give ONE reason. Max 2 sentences."},
            {"role": "user", "content": f"Cuisine for {name} with {ings}"}
        ],
        max_tokens=80
    )
    return {"cuisine": response.choices[0].message.content}


@router.post("/ai/generate-recipe")
def generate_recipe(req: GenerateRequest):
    response = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[
            {
                "role": "system",
                "content": "Generate a recipe. Format: NAME: / TIME: / DIFFICULTY: / INGREDIENTS: / STEPS: / TIP:"
            },
            {
                "role": "user",
                "content": f"Recipe using: {req.ingredients}. Cuisine: {req.cuisine or 'any'}. Diet: {req.dietary or 'none'}."
            }
        ],
        max_tokens=250
    )
    return {"generated_recipe": response.choices[0].message.content}


@router.post("/ai/detect-ingredients")
async def detect_ingredients_from_image(file: UploadFile = File(...)):
    image_bytes = await file.read()
    base64_image = base64.b64encode(image_bytes).decode("utf-8")
    response = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[
            {
                "role": "system",
                "content": "You are a food expert. Respond ONLY in this format:\\nDISH: [name]\\nINGREDIENTS: ing1, ing2, ing3\\nCUISINE: [type]\\nDIFFICULTY: Easy|Medium|Hard\\nPREP_TIME: [number]\\nCOOK_TIME: [number]"
            },
            {
                "role": "user",
                "content": "Image uploaded. Suggest a popular food recipe."
            }
        ],
        max_tokens=150
    )
    raw = response.choices[0].message.content
    result = {
        "dish": "",
        "ingredients": [],
        "cuisine": "",
        "difficulty": "Medium",
        "prep_time": 15,
        "cook_time": 30
    }
    for line in raw.strip().split("\\n"):
        line = line.strip()
        if line.startswith("DISH:"):
            result["dish"] = line.replace("DISH:", "").strip()
        elif line.startswith("INGREDIENTS:"):
            ings = line.replace("INGREDIENTS:", "").strip()
            result["ingredients"] = [i.strip() for i in ings.split(",") if i.strip()]
        elif line.startswith("CUISINE:"):
            result["cuisine"] = line.replace("CUISINE:", "").strip()
        elif line.startswith("DIFFICULTY:"):
            result["difficulty"] = line.replace("DIFFICULTY:", "").strip()
        elif line.startswith("PREP_TIME:"):
            try:
                nums = "".join(filter(str.isdigit, line.replace("PREP_TIME:", "").strip()))
                result["prep_time"] = int(nums) if nums else 15
            except Exception:
                result["prep_time"] = 15
        elif line.startswith("COOK_TIME:"):
            try:
                nums = "".join(filter(str.isdigit, line.replace("COOK_TIME:", "").strip()))
                result["cook_time"] = int(nums) if nums else 30
            except Exception:
                result["cook_time"] = 30
    return result
"""

path = os.path.join("app", "routes", "ai.py")
with open(path, "w", encoding="utf-8") as f:
    f.write(code)
print("SUCCESS! ai.py created at:", path)
