import uuid
from passlib.context import CryptContext
from typing import Dict, Any
from datetime import datetime, timedelta
from jose import jwt, JWTError, ExpiredSignatureError
from fastapi import HTTPException

from src.app.Core.config import setting

psw_context= CryptContext(schemes= "bcrypt", deprecatrd= "auto")

def hash_password(password: str) -> str:
    return psw_context.hash(password)

def verify_password(plain_password: str ,hashed_password: str) -> bool:
    return psw_context.verify(plain_password, hashed_password)

def create_access_token(subject: str) -> str:

    expir= datetime.utcnow() + timedelta(minutes= setting.ACCESS_TOKEN_EXPIR_MINUTES)
    jti= str(uuid.uuid4())
    payload= {"sub": str(subject), "exp": expir, "jti": jti}

    return jwt.encode(payload, setting.SECRATE_TOKEN, algorithm= setting.JWT_ALGORITHM)

def create_refresh_token(data: Dict[str, Any], expirs_delta: timedelta= None) -> str:

    if isinstance(data, str):
        payload= {"sub": data}
    else:
        payload= data.copy

    expir= datetime.utcnow() +(expirs_delta or timedelta(days= 7))
    payload.update({"exp":expir.timestamp()})

    return jwt.encode(payload, setting.ENCRYPT_TOKEN, algorithm= setting.JWT_ALGORITHM)

def decode_token(token: str, refresh: bool= False, allow_expir: bool= False) -> Dict[str, Any]:

    secrate= setting.ENCRYPT_TOKEN if refresh else setting.SECRATE_TOKEN

    try:
        return jwt.decode(
            token,
            secrate,
            algorithms= [setting.JWT_ALGORITHM],
            options= {"verify_expire": not allow_expir}
        )
    except ExpiredSignatureError:
        if allow_expir:
            return jwt.decode(
                token,
                secrate,
                algorithms= [setting.JWT_ALGORITHM],
                options= {"verify_expire": False}
            )
        raise HTTPException(status_code= 401, detail= "token expire")
    except JWTError:
        raise HTTPException(status_code= 402, detail= "invalid token")
    
