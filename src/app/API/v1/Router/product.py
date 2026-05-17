from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlmodel import select

from src.app.Core.db import get_session
from src.app.Models.model import Product

router= APIRouter()

#data add
@router.post("/add", response_model= Product)
async def add(product: Product, session: AsyncSession= Depends(get_session)):

    session.add(product)
    await session.commit()
    await session.refresh(product)

    return product

#all data viwe
@router.get("/viwe_all", response_model= list[Product])
async def viwe_all(session: AsyncSession= Depends(get_session)):

    result= await session.execute(select(Product))
    product= result.all()

    if not product:
        raise HTTPException(status_code= 401, detail= "empty")
    
    return product

#single data viwe
@router.get("/single_viwe/{p_id}", response_model= Product)
async def single_viwe(p_id: int, session: AsyncSession= Depends(get_session)):

    product= await session.get(select(Product, p_id))

    if not product:
        raise HTTPException(status_code= 402, detail= "empty")
    
    return product

#update data
@router.put("/update/{p_id}", response_model= Product)
async def update(p_id: int, u_product: Product, session: AsyncSession= Depends(get_session)):

    product= await session.get(Product, p_id)

    if not product:
        raise HTTPException(status_code= 403, detail= "no product to update")
    
    product.name = u_product.name
    product.price = u_product.price
    product.stock = u_product.stock

    session.add(product)
    await session.commit()
    await session.refresh(product)

    return product

#delet data
@router.delete("/delete/{p_id}", response_model= Product)
async def delete(p_id: int, session: AsyncSession= Depends(get_session)):

    product= await session.get(Product, p_id)

    if not product:
        raise HTTPException(status_code= 404, detail= "no product to delete")
    
    await session.delete(product)
    await session.commit()

    return product
