from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.app.Schemas.schema import Create_User, Login_User
from src.app.Schemas.token_schema import IToken
from src.app.Core.security import hash_password, verify_password, create_access_token, create_refresh_token
from src.app.Models.model import USER
from src.app.Core.db import get_session


router= APIRouter()

@router.post("/register")
async def register(user: Create_User, session: AsyncSession= Depends(get_session)):

    result= await session.execute(select(USER).where(USER.email == user.email))
    existing_user= result.scalars().first()

    if existing_user:
        raise HTTPException(status_code= 409, detail= "user all ready exist")
    
    db_user= USER(
        username= user.username,
        email= user.email,
        hashed_password= hash_password(user.hashed_password)
    )

    access_token= create_access_token(subject= str())
    refresh_token= create_refresh_token(data= str())

    session.add(db_user)
    await session.commit()
    await session.refresh(db_user)

    return IToken(
        access_token= access_token,
        refresh_token= refresh_token,
        token_type= "bearer"
    )

@router.post("/login")
async def login(user: Login_User, session: AsyncSession= Depends(get_session)):

    result= await session.execute(select(USER).where(USER.email == user.email))
    db_user= result.scalars().first()

    if not db_user:
        raise HTTPException(status_code= 409, detail= "user not exist")
    
    if not verify_password(user.hashed_password, db_user.hashed_password):
        raise HTTPException(status_code= 401, detail= "wrong password")
    
    return {"massage":f"welcome {db_user.username}"}

