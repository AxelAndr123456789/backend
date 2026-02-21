import os
import pyodbc
from typing import Optional
from dotenv import load_dotenv

# Cargar variables de entorno
load_dotenv()


class DatabaseConnection:
    """Clase para manejar la conexión a SQL Server sin ORM"""

    def __init__(self):
        self.server = os.getenv("DB_SERVER", r".\SQLEXPRESS")
        self.database = os.getenv("DB_NAME", "PRUEBA")
        self.username = os.getenv("DB_USER", "sa")
        self.password = os.getenv("DB_PASSWORD", "123456")
        self.connection: Optional[pyodbc.Connection] = None

    def get_connection_string(self) -> str:
        """Genera el string de conexión para SQL Server"""
        return (
            f"DRIVER={{ODBC Driver 17 for SQL Server}};"
            f"SERVER={self.server};"
            f"DATABASE={self.database};"
            f"UID={self.username};"
            f"PWD={self.password}"
        )

    def connect(self) -> pyodbc.Connection:
        """Establece la conexión con la base de datos"""
        if self.connection is None:
            self.connection = pyodbc.connect(
                self.get_connection_string(), autocommit=True
            )
        return self.connection

    def disconnect(self):
        """Cierra la conexión con la base de datos"""
        if self.connection:
            self.connection.close()
            self.connection = None

    def execute_query(self, query: str, params: tuple = ()) -> list:
        """Ejecuta una consulta SELECT y retorna los resultados"""
        conn = self.connect()
        cursor = conn.cursor()
        try:
            cursor.execute(query, params)
            result = cursor.fetchall()
            conn.commit()  # Commit para liberar locks
            return result
        finally:
            cursor.close()

    def execute_command(self, query: str, params: tuple = ()) -> int:
        """Ejecuta un comando INSERT/UPDATE/DELETE y retorna el número de filas afectadas"""
        conn = self.connect()
        cursor = conn.cursor()
        try:
            cursor.execute(query, params)
            conn.commit()
            return cursor.rowcount
        finally:
            cursor.close()

    def execute_insert(self, query: str, params: tuple = ()):
        """Ejecuta un INSERT y retorna el ID generado usando OUTPUT INSERTED.id"""
        conn = self.connect()
        cursor = conn.cursor()
        try:
            cursor.execute(query, params)
            result = cursor.fetchone()
            conn.commit()

            if result and result[0] is not None:
                # Convertir Decimal a int si es necesario
                return int(result[0])
            return None
        finally:
            cursor.close()

    def execute_scalar(self, query: str, params: tuple = ()):
        """Ejecuta una consulta y retorna un solo valor"""
        conn = self.connect()
        cursor = conn.cursor()
        try:
            cursor.execute(query, params)
            result = cursor.fetchone()
            return result[0] if result else None
        finally:
            cursor.close()

    def execute_stored_procedure(self, procedure_name: str, params: tuple = ()):
        """Ejecuta un procedimiento almacenado y retorna los resultados"""
        conn = self.connect()
        cursor = conn.cursor()
        try:
            cursor.execute(
                f"EXEC {procedure_name} {', '.join(['?'] * len(params))}", params
            )
            result = cursor.fetchall()
            columns = (
                [column[0] for column in cursor.description]
                if cursor.description
                else []
            )
            conn.commit()
            return result, columns
        except pyodbc.Error as e:
            conn.rollback()
            raise Exception(str(e))
        finally:
            cursor.close()


# Instancia global de conexión
db = DatabaseConnection()
