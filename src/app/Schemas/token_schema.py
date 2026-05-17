from pydantic import BaseModel
from typing import Optional

class Token(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str= "bearer"

class Token_Payload(BaseModel):
    sub: Optional[str]= None
    exp: Optional[str]= None

class IToken(BaseModel):
    access_token: str
    token_type: str
    