from sqlmodel import SQLModel

class Product(SQLModel):
    p_id: int
    name: str
    price: float
    stock: int

class Read_User(SQLModel):
    u_id: int
    username: str
    email: str
    hashed_password: str

class Create_User(SQLModel):
    username: str
    email: str
    hashed_password: str

class Login_User(SQLModel):
    email: str
    hashed_password: str
    