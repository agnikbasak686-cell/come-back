from fastapi import APIRouter

from src.app.API.v1.Router import auth, product

api_router= APIRouter()

api_router.include_router(auth.router, prefix="/auth", tags=["auth"])
api_router.include_router(product.router, prefix="/product", tags=["product"])
