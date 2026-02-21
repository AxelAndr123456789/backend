from fastapi import APIRouter, HTTPException, status
from src.repositories.user_repository import UserRepository


router = APIRouter(prefix="/auth", tags=["Autenticación"])


@router.post("/register")
async def register(request_data: dict):
    """
    Endpoint para registrar un nuevo usuario.
    """
    correo = request_data.get("correo", "").strip()
    contraseña = request_data.get("contraseña", "").strip()

    if not correo or not contraseña:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Correo y contraseña son requeridos",
        )

    # Validar que el correo tenga el dominio @continental.edu.pe
    if not correo.endswith("@continental.edu.pe"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="El correo debe tener el dominio @continental.edu.pe",
        )

    try:
        try:
            new_user = UserRepository.create_user(correo=correo, contraseña=contraseña)
        except ValueError as ve:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=str(ve),
            )

        if new_user:
            return {
                "success": True,
                "message": new_user["mensaje"],
                "user": {
                    "id": new_user["id"],
                    "correo": correo,
                },
            }
        else:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Error al registrar el usuario",
            )

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error interno del servidor: {str(e)}",
        )


@router.post("/login")
async def login(request_data: dict):
    """
    Endpoint para iniciar sesión.
    """
    correo = request_data.get("correo", "").strip()
    contraseña = request_data.get("contraseña", "").strip()

    if not correo or not contraseña:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Correo y contraseña son requeridos",
        )

    # Validar que el correo tenga el dominio @continental.edu.pe
    if not correo.endswith("@continental.edu.pe"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="El correo debe tener el dominio @continental.edu.pe",
        )

    try:
        user = None
        try:
            user = UserRepository.authenticate_user(
                correo=correo, contraseña=contraseña
            )
        except ValueError as ve:
            error_msg = str(ve)
            if "Usuario no encontrado" in error_msg:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND, detail=error_msg
                )
            elif "Contraseña incorrecta" in error_msg:
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED, detail=error_msg
                )

        if user is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Usuario no encontrado"
            )

        return {
            "success": True,
            "message": "Login exitoso",
            "user": {
                "id": user["id"],
                "correo": user["correo"],
                "fecha_registro": user["fecha_registro"],
            },
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error interno del servidor: {str(e)}",
        )
