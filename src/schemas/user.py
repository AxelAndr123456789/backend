from pydantic import BaseModel, EmailStr, field_validator
from typing import Optional
from datetime import datetime


# Dominio permitido
ALLOWED_DOMAIN = "@continental.edu.pe"


def validate_continental_domain(correo: str) -> str:
    """Valida que el correo tenga el dominio @continental.edu.pe"""
    if not correo.lower().endswith(ALLOWED_DOMAIN.lower()):
        raise ValueError(f"El correo debe tener el dominio {ALLOWED_DOMAIN}")
    return correo


class UserBase(BaseModel):
    """Schema base para usuario"""

    correo: EmailStr

    @field_validator("correo")
    @classmethod
    def validate_domain(cls, v: str) -> str:
        return validate_continental_domain(v)


class UserCreate(UserBase):
    """Schema para crear un nuevo usuario (registro)"""

    contraseña: str

    class Config:
        json_schema_extra = {
            "example": {
                "correo": "usuario@continental.edu.pe",
                "contraseña": "password123",
            }
        }


class UserLogin(UserBase):
    """Schema para login de usuario"""

    contraseña: str

    class Config:
        json_schema_extra = {
            "example": {
                "correo": "usuario@continental.edu.pe",
                "contraseña": "password123",
            }
        }


class UserResponse(BaseModel):
    """Schema para respuesta de usuario (sin contraseña)"""

    id: int
    correo: EmailStr
    fecha_registro: datetime

    class Config:
        from_attributes = True
        json_schema_extra = {
            "example": {
                "id": 1,
                "correo": "usuario@continental.edu.pe",
                "fecha_registro": "2024-01-01T00:00:00",
            }
        }


class AuthResponse(BaseModel):
    """Schema para respuesta de autenticación"""

    success: bool
    message: str
    user: Optional[UserResponse] = None

    class Config:
        json_schema_extra = {
            "example": {
                "success": True,
                "message": "Autenticación exitosa",
                "user": {
                    "id": 1,
                    "correo": "usuario@continental.edu.pe",
                    "fecha_registro": "2024-01-01T00:00:00",
                },
            }
        }
