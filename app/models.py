from sqlalchemy import Column, String, Text, Integer, DateTime, ForeignKey, Table
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from datetime import datetime
import uuid

Base = declarative_base()

# Junction table for Recipe <-> Ingredient (many-to-many)
recipe_ingredient = Table(
    "recipe_ingredient",
    Base.metadata,
    Column("recipe_id", String, ForeignKey("recipes.id")),
    Column("ingredient_id", String, ForeignKey("ingredients.id"))
)

class Category(Base):
    __tablename__ = "categories"
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    name = Column(String, nullable=False, unique=True)
    description = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
    recipes = relationship("Recipe", back_populates="category")

class Ingredient(Base):
    __tablename__ = "ingredients"
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    name = Column(String, nullable=False, unique=True)
    unit = Column(String)
    created_at = Column(DateTime, default=datetime.utcnow)
    recipes = relationship("Recipe", secondary=recipe_ingredient, back_populates="ingredients")

class Recipe(Base):
    __tablename__ = "recipes"
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    name = Column(String, nullable=False)
    description = Column(Text)
    steps = Column(Text)
    prep_time = Column(Integer)
    cook_time = Column(Integer)
    servings = Column(Integer)
    difficulty = Column(String, default="Medium")
    rating = Column(Integer, default=0)
    image = Column(Text) 
    category_id = Column(String, ForeignKey("categories.id"))
    created_at = Column(DateTime, default=datetime.utcnow)
    category = relationship("Category", back_populates="recipes")
    ingredients = relationship("Ingredient", secondary=recipe_ingredient, back_populates="recipes")
class Favourite(Base):
    __tablename__ = "favourites"
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    recipe_id = Column(String, ForeignKey("recipes.id"))
    created_at = Column(DateTime, default=datetime.utcnow)
    recipe = relationship("Recipe")
    