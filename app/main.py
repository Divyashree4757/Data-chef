from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from .database import init_db
from .routes.recipes import router as recipes_router
from .routes.ingredients import router as ingredients_router
from .routes.categories import router as categories_router
from .routes.ai import router as ai_router
from .routes.favourites import router as favourites_router
from .routes.shopping import router as shopping_router
from .routes.analytics import router as analytics_router
from .routes.meal_planner import router as meal_planner_router
import os
from contextlib import asynccontextmanager

@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    print("✅ DATA CHEF Database ready!")
    print("✅ All routes loaded!")
    print("✅ Server started!")
    yield

app = FastAPI(title="DATA CHEF", version="2.0.0", lifespan=lifespan)

app.include_router(recipes_router, prefix="/api")
app.include_router(ingredients_router, prefix="/api")
app.include_router(categories_router, prefix="/api")
app.include_router(ai_router, prefix="/api")
app.include_router(favourites_router, prefix="/api")
app.include_router(shopping_router, prefix="/api")
app.include_router(analytics_router, prefix="/api")
app.include_router(meal_planner_router, prefix="/api")

@app.get("/", response_class=HTMLResponse)
def root():
    with open("app/templates/index.html", "r", encoding="utf-8") as f:
        return HTMLResponse(content=f.read())

@app.get("/health")
def health():
    return {
        "status": "ok",
        "version": "2.0.0",
        "features": [
            "recipes", "ingredients", "categories",
            "favourites", "shopping-list", "analytics",
            "meal-planner", "ai-chef", "ai-generate",
            "cuisine-detector", "nutrition", "cooking-tips"
        ]
    }