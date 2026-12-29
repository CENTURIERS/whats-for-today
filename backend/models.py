from __future__ import annotations

from datetime import date, datetime

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    Date,
    DateTime,
    Float,
    ForeignKey,
    Index,
    Integer,
    String,
    UniqueConstraint,
    func,
)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    pass


# User + auth tokeny


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    nickname: Mapped[str | None] = mapped_column(String)
    email: Mapped[str | None] = mapped_column(String)
    hashed_password: Mapped[str | None] = mapped_column(String)
    firstname: Mapped[str | None] = mapped_column(String)
    surname: Mapped[str | None] = mapped_column(String)
    photo_url: Mapped[str | None] = mapped_column(String)
    created_at: Mapped[datetime | None] = mapped_column(DateTime)
    updated_at: Mapped[datetime | None] = mapped_column(DateTime)
    deleted_at: Mapped[datetime | None] = mapped_column(DateTime)
    is_active: Mapped[bool | None] = mapped_column(Boolean)

    recipes: Mapped[list[Recipe]] = relationship(back_populates="author")
    ratings: Mapped[list[Rating]] = relationship(back_populates="user")
    comments: Mapped[list[Comment]] = relationship(back_populates="user")
    meal_plans: Mapped[list[MealPlan]] = relationship(back_populates="user")
    password_reset_tokens: Mapped[list[PasswordResetToken]] = relationship(
        back_populates="user"
    )
    email_verification_tokens: Mapped[list[EmailVerificationToken]] = relationship(
        back_populates="user"
    )

    __table_args__ = (
        Index("uq_users_email_lower", func.lower(email), unique=True),
        Index("uq_users_nickname_lower", func.lower(nickname), unique=True),
    )


class PasswordResetToken(Base):
    __tablename__ = "password_reset_token"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"))
    token: Mapped[str] = mapped_column(String, nullable=False, unique=True)
    expires_at: Mapped[datetime | None] = mapped_column(DateTime)
    used_at: Mapped[datetime | None] = mapped_column(DateTime)
    created_at: Mapped[datetime | None] = mapped_column(DateTime)

    user: Mapped[User | None] = relationship(back_populates="password_reset_tokens")


class EmailVerificationToken(Base):
    __tablename__ = "email_verification_token"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"))
    token: Mapped[str] = mapped_column(String, nullable=False, unique=True)
    expires_at: Mapped[datetime | None] = mapped_column(DateTime)
    used_at: Mapped[datetime | None] = mapped_column(DateTime)
    created_at: Mapped[datetime | None] = mapped_column(DateTime)

    user: Mapped[User | None] = relationship(back_populates="email_verification_tokens")


# kateogire / tagi / skladniki (slowniki)


class Category(Base):
    __tablename__ = "category"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str | None] = mapped_column(String)
    description: Mapped[str | None] = mapped_column(String)

    recipes: Mapped[list[Recipe]] = relationship(back_populates="category")


class Tag(Base):
    __tablename__ = "tag"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str | None] = mapped_column(String)
    description: Mapped[str | None] = mapped_column(String)
    color: Mapped[str | None] = mapped_column(String)
    emoji: Mapped[str | None] = mapped_column(String)

    recipe_tags: Mapped[list[RecipeTag]] = relationship(back_populates="tag")


class Ingredient(Base):
    __tablename__ = "ingredient"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str | None] = mapped_column(String)
    origin: Mapped[str | None] = mapped_column(String)
    type: Mapped[str | None] = mapped_column(String)
    description: Mapped[str | None] = mapped_column(String)
    photo_url: Mapped[str | None] = mapped_column(String)

    recipe_ingredients: Mapped[list[RecipeIngredient]] = relationship(
        back_populates="ingredient"
    )

    __table_args__ = (
        Index("uq_ingredient_name_lower", func.lower(name), unique=True),
    )


# Recipe + powiazanie tabele


class Recipe(Base):
    __tablename__ = "recipe"
    __table_args__ = (
        UniqueConstraint("source", "external_id", name="uq_recipe_source_external_id"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"))
    external_id: Mapped[str | None] = mapped_column(String, nullable=True)
    source: Mapped[str | None] = mapped_column(String, nullable=True)
    name: Mapped[str | None] = mapped_column(String)
    description: Mapped[str | None] = mapped_column(String)
    estimated_time: Mapped[int | None] = mapped_column(Integer, nullable=True)
    portions: Mapped[int | None] = mapped_column(Integer, nullable=True)
    category_id: Mapped[int] = mapped_column(ForeignKey("category.id"), nullable=False)
    introduction: Mapped[str | None] = mapped_column(String)
    summary: Mapped[str | None] = mapped_column(String)
    rating_number: Mapped[float | None] = mapped_column(Float)
    photo_url: Mapped[str | None] = mapped_column(String)
    created_at: Mapped[datetime | None] = mapped_column(DateTime)
    updated_at: Mapped[datetime | None] = mapped_column(DateTime)
    deleted_at: Mapped[datetime | None] = mapped_column(DateTime)

    author: Mapped[User | None] = relationship(back_populates="recipes")
    category: Mapped[Category] = relationship(back_populates="recipes")
    steps: Mapped[list[RecipeStep]] = relationship(back_populates="recipe")
    recipe_ingredients: Mapped[list[RecipeIngredient]] = relationship(
        back_populates="recipe"
    )
    recipe_tags: Mapped[list[RecipeTag]] = relationship(back_populates="recipe")
    ratings: Mapped[list[Rating]] = relationship(back_populates="recipe")
    comments: Mapped[list[Comment]] = relationship(back_populates="recipe")
    meal_plans: Mapped[list[MealPlan]] = relationship(back_populates="recipe")


class RecipeStep(Base):
    __tablename__ = "recipe_step"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    recipe_id: Mapped[int | None] = mapped_column(ForeignKey("recipe.id"))
    step_number: Mapped[int | None] = mapped_column(Integer)
    instructions: Mapped[str | None] = mapped_column(String)

    recipe: Mapped[Recipe | None] = relationship(back_populates="steps")


class RecipeIngredient(Base):
    __tablename__ = "recipe_ingredient"

    recipe_id: Mapped[int] = mapped_column(
        ForeignKey("recipe.id"), primary_key=True, nullable=False
    )
    ingredient_id: Mapped[int] = mapped_column(
        ForeignKey("ingredient.id"), primary_key=True, nullable=False
    )
    raw_measure: Mapped[str | None] = mapped_column(String, nullable=True)
    amount: Mapped[float | None] = mapped_column(Float, nullable=True)
    unit: Mapped[str | None] = mapped_column(String, nullable=True)

    recipe: Mapped[Recipe] = relationship(back_populates="recipe_ingredients")
    ingredient: Mapped[Ingredient] = relationship(back_populates="recipe_ingredients")


class RecipeTag(Base):
    __tablename__ = "recipe_tag"

    recipe_id: Mapped[int] = mapped_column(
        ForeignKey("recipe.id"), primary_key=True
    )
    tag_id: Mapped[int] = mapped_column(ForeignKey("tag.id"), primary_key=True)

    recipe: Mapped[Recipe] = relationship(back_populates="recipe_tags")
    tag: Mapped[Tag] = relationship(back_populates="recipe_tags")


class Rating(Base):
    __tablename__ = "rating"
    __table_args__ = (
        UniqueConstraint("user_id", "recipe_id", name="uq_rating_user_recipe"),
        CheckConstraint("rating >= 1 AND rating <= 5", name="ck_rating_value"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    rating: Mapped[int] = mapped_column(Integer, nullable=False)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)
    recipe_id: Mapped[int] = mapped_column(ForeignKey("recipe.id"), nullable=False)
    topic: Mapped[str | None] = mapped_column(String)
    description: Mapped[str | None] = mapped_column(String)
    photo_url: Mapped[str | None] = mapped_column(String)
    created_at: Mapped[datetime | None] = mapped_column(DateTime)
    updated_at: Mapped[datetime | None] = mapped_column(DateTime)
    deleted_at: Mapped[datetime | None] = mapped_column(DateTime)

    user: Mapped[User] = relationship(back_populates="ratings")
    recipe: Mapped[Recipe] = relationship(back_populates="ratings")


class Comment(Base):
    __tablename__ = "comment"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"))
    recipe_id: Mapped[int | None] = mapped_column(ForeignKey("recipe.id"))
    topic: Mapped[str | None] = mapped_column(String)
    description: Mapped[str | None] = mapped_column(String)
    comment_parent_id: Mapped[int | None] = mapped_column(ForeignKey("comment.id"))
    photo_url: Mapped[str | None] = mapped_column(String)
    created_at: Mapped[datetime | None] = mapped_column(DateTime)
    updated_at: Mapped[datetime | None] = mapped_column(DateTime)
    deleted_at: Mapped[datetime | None] = mapped_column(DateTime)

    user: Mapped[User | None] = relationship(back_populates="comments")
    recipe: Mapped[Recipe | None] = relationship(back_populates="comments")
    parent: Mapped[Comment | None] = relationship(
        back_populates="replies",
        remote_side="Comment.id",
    )
    replies: Mapped[list[Comment]] = relationship(back_populates="parent")


class MealPlan(Base):
    __tablename__ = "meal_plan"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"))
    recipe_id: Mapped[int | None] = mapped_column(ForeignKey("recipe.id"))
    planned_date: Mapped[date | None] = mapped_column(Date)
    meal_type: Mapped[str | None] = mapped_column(String)
    portions: Mapped[int | None] = mapped_column(Integer, nullable=True)

    user: Mapped[User | None] = relationship(back_populates="meal_plans")
    recipe: Mapped[Recipe | None] = relationship(back_populates="meal_plans")