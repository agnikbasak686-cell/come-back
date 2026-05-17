import os
import warnings
import secrets

from enum import Enum
from typing import Any
from pydantic import (
    PostgresDsn,
    field_validator,
    model_validator,
    computed_field
)
from pydantic_core.core_schema import FieldValidationInfo
from pydantic_settings import BaseSettings, SettingsConfigDict

class Mode_Enum(str, Enum):
    development= "development"

class Settings(BaseSettings):
    MODE: Mode_Enum= Mode_Enum.development
    API_VERSION: str
    PROJECT_NAME: str

    ACCESS_TOKEN_EXPIR_MINUTES: int= 60*24
    REFRESH_TOKEN_EXPIR_MINUTES: int= 60*24

    SECRATE_TOKEN: str= secrets.token_urlsafe(32) 
    ENCRYPT_TOKEN: str= secrets.token_urlsafe(32)

    JWT_ALGORITHM: str

    DATABASE_USER: str
    DATABASE_PASSWORD: str
    DATABASE_HOST: str
    DATABASE_PORT: int
    DATABASE_NAME: str

    DB_POOL_SIZE: int
    WEB_CONCURRENCY: int

    REDIS_HOST: str
    REDIS_PORT: int

    @computed_field
    @property
    def pool_size(self) -> int:
        return max(self.DB_POOL_SIZE // self.WEB_CONCURRENCY, 3)
    
    ASYNC_DB_URI: PostgresDsn | str= ""
    @field_validator("ASYNC_DB_URI", mode= "after")
    def assemble_async_db_uri(cls, v: str | None, info: FieldValidationInfo) -> Any:
        data= info.data
        db_name= str(data.get("DATABASE_NAME", "")).strip("/")
        if not v:
            return PostgresDsn.build(
                scheme= "postgresql+asyncpg",
                username= data["DATABASE_USER"],
                password= data["DATABASE_PASSWORD"],
                host= data["DATABASE_HOST"],
                port= data["DATABASE_PORT"],
                path= db_name
            )
        return v
    
    REDIS_URL: str=""
    @field_validator("REDIS_URL", mode= "after")
    def assemble_redis_url(cls, v: str | None, info: FieldValidationInfo) -> Any:
        data= info.data

        if not v:
            return f"redis://{data["REDIS_HOST"]}:{data["REDIS_PORT"]}"
        return v
    
    @model_validator(mode= "after")
    def chake_defult_secrate(self) -> "Settings":
        for filed in ["DATABASE_PASSWORD","DATABASE_NAME"]:

            value= getattr(self, filed, None)
            if value == "change this":
                massage=(f"{filed} is change this")

            if self.MODE == "development":
                warnings.warn(massage)
            else:
                raise ValueError(massage)
            
        return self
    
    model_config= SettingsConfigDict(
        env_file= os.path.expanduser(".env"),
        case_sensitive= True,
        extra= "ignore"
    )

setting= Settings()
