from typing import Optional, Dict, Any
from src.repositories.db import db


class UserRepository:
    """Repositorio para operaciones CRUD de usuarios usando procedimientos almacenados"""

    @staticmethod
    def create_user(correo: str, contraseña: str) -> Optional[Dict[str, Any]]:
        """Crea un nuevo usuario usando sp_InsertarUsuario"""
        try:
            result, columns = db.execute_stored_procedure(
                "sp_InsertarUsuario", (correo, contraseña)
            )

            if result:
                row = result[0]
                return {"id": int(row[0]), "mensaje": row[1]}
            return None

        except Exception as e:
            error_msg = str(e)
            if "El correo ya está registrado" in error_msg:
                raise ValueError("El correo ya está registrado")
            print(f"Error al crear usuario: {e}")
            return None

    @staticmethod
    def get_user_by_email(correo: str) -> Optional[Dict[str, Any]]:
        """Obtiene un usuario por su correo usando sp_ObtenerUsuarioPorCorreo"""
        try:
            result, columns = db.execute_stored_procedure(
                "sp_ObtenerUsuarioPorCorreo", (correo,)
            )

            if result:
                row = result[0]
                return {
                    "id": row[0],
                    "correo": row[1],
                    "contraseña": row[2],
                    "fecha_registro": row[3],
                }
            return None

        except Exception as e:
            print(f"Error al obtener usuario: {e}")
            return None

    @staticmethod
    def authenticate_user(correo: str, contraseña: str) -> Optional[Dict[str, Any]]:
        """Autentica un usuario usando sp_AutenticarUsuario"""
        try:
            result, columns = db.execute_stored_procedure(
                "sp_AutenticarUsuario", (correo, contraseña)
            )

            if result:
                row = result[0]
                user_id = int(row[0])

                if user_id == -1:
                    raise ValueError("Contraseña incorrecta")
                elif user_id == -2:
                    raise ValueError("Usuario no encontrado")

                return {
                    "id": user_id,
                    "correo": row[1],
                    "fecha_registro": row[2],
                }
            return None

        except ValueError:
            raise
        except Exception as e:
            print(f"Error al autenticar usuario: {e}")
            return None

    @staticmethod
    def get_user_by_id(user_id: int) -> Optional[Dict[str, Any]]:
        """Obtiene un usuario por su ID usando sp_ObtenerUsuarioPorId"""
        try:
            result, columns = db.execute_stored_procedure(
                "sp_ObtenerUsuarioPorId", (user_id,)
            )

            if result:
                row = result[0]
                user_id_result = int(row[0])

                if user_id_result == -1:
                    raise ValueError("ID de usuario inválido")
                elif user_id_result == -2:
                    return None

                return {
                    "id": user_id_result,
                    "correo": row[1],
                    "fecha_registro": row[2],
                }
            return None

        except ValueError:
            raise
        except Exception as e:
            print(f"Error al obtener usuario por ID: {e}")
            return None
