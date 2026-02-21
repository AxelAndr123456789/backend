from fastapi import APIRouter, HTTPException, status
from src.repositories.respuesta_repository import RespuestaRepository


router = APIRouter(prefix="/votos", tags=["Votación"])


@router.post("/registrar")
async def registrar_voto(request_data: dict):
    """
    Endpoint para registrar el voto de un usuario.
    respuesta debe ser un número del 1 al 4.
    """
    correo = request_data.get("correo", "").strip()
    respuesta = request_data.get("respuesta")

    if not correo:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="El correo es requerido",
        )

    if respuesta is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="La respuesta es requerida",
        )

    try:
        respuesta = int(respuesta)
    except ValueError, TypeError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="La respuesta debe ser un número",
        )

    if respuesta < 1 or respuesta > 4:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="La respuesta debe ser un número entre 1 y 4",
        )

    try:
        result = RespuestaRepository.save_respuesta(correo=correo, respuesta=respuesta)

        if result:
            return {
                "success": True,
                "message": result["mensaje"],
                "data": {
                    "id": result["id"],
                    "correo": correo,
                    "respuesta": respuesta,
                },
            }
        else:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Error al registrar el voto",
            )

    except ValueError as ve:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(ve),
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error interno del servidor: {str(e)}",
        )
