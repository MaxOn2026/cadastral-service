from pydantic import BaseModel, Field, EmailStr


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"

    model_config = {
        "json_schema_extra": {
            "example": {
                "access_token": "eyJhbGciOiJIUzI1NiIs...",
                "token_type": "bearer"
            }
        }
    }


class TokenData(BaseModel):
    username: str | None = None


class UserBase(BaseModel):
    username: str = Field(min_length=3, max_length=50)
    email: EmailStr | None = None
    full_name: str | None = None


class UserCreate(UserBase):
    password: str = Field(min_length=6, max_length=100)


class UserResponse(UserBase):
    disabled: bool = False

    model_config = {"from_attributes": True}


class UserInDB(UserResponse):
    hashed_password: str