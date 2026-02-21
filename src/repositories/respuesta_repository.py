from typing import Optional, Dict, Any
from src.repositories.db import db


class RespuestaRepository:
    """Repositorio para manejar respuestas/votos"""

    @staticmethod
    def save_respuesta(correo: str, respuesta: int) -> Optional[Dict[str, Any]]:
        """Registra la respuesta del usuario usando sp_InsertarRespuesta"""
        try:
            result, columns = db.execute_stored_procedure(
                "sp_InsertarRespuesta", (correo, respuesta)
            )

            if result:
                row = result[0]
                return {"id": int(row[0]), "mensaje": row[1]}
            return None 

        except Exception as e:
            error_msg = str(e)
            if "ya ha votado" in error_msg:
                raise ValueError("El usuario ya ha votado")
            elif "no existe" in error_msg:
                raise ValueError("El usuario no existe")
            elif "entre 1 y 4" in error_msg:
                raise ValueError("La respuesta debe ser un número entre 1 y 4")
            print(f"Error al guardar respuesta: {e}")
            return None
