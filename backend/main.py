from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from imports.router import router as imports_router
from pantry.router import router as pantry_router
from ratings.router import router as ratings_router
from recipes.router import router as recipes_router

app = FastAPI(title="What's for Today")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(recipes_router)
app.include_router(imports_router)
app.include_router(ratings_router)
app.include_router(pantry_router)


@app.get("/")
def read_root():
    return {"message": "Backend działa!"}