from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from src.apis.auth import router as auth_router
from src.apis.votos import router as votos_router
from src.repositories.db import db


app = FastAPI(
    title="API de Autenticación",
    description="API para login y registro de usuarios con SQL Server",
    version="1.0.0",
)

# Configuración de CORS para frontend local y apps móviles
# Permite conexiones desde localhost:51363 (frontend) y desde cualquier origen (apps móviles)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:51363",  # Frontend local
        "http://192.168.43.218:8000",  # API en red local
        "*",  # Apps móviles (Flutter/React Native)
    ],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["*"],
    expose_headers=["*"],
    max_age=3600,
)


# Manejador de errores de validación
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    errors = exc.errors()
    for error in errors:
        if "correo" in error.get("loc", []):
            if (
                "dominio" in error.get("msg", "").lower()
                or "domain" in error.get("msg", "").lower()
            ):
                return JSONResponse(
                    status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                    content={
                        "success": False,
                        "message": "El correo debe tener el dominio @continental.edu.pe",
                    },
                )
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={"success": False, "message": "Datos de entrada inválidos"},
    )


# Incluir rutas de autenticación
app.include_router(auth_router)

# Incluir rutas de votación
app.include_router(votos_router)


# Endpoint raíz (oculto en documentación)
@app.get("/", include_in_schema=False)
async def root():
    return {"message": "API de Autenticación", "version": "1.0.0"}


# Ocultar schemas de la documentación
def custom_openapi():
    if app.openapi_schema:
        return app.openapi_schema
    from fastapi.openapi.utils import get_openapi

    openapi_schema = get_openapi(
        title=app.title,
        version=app.version,
        description=app.description,
        routes=app.routes,
    )

    # Eliminar schemas
    if "components" in openapi_schema:
        del openapi_schema["components"]

    # Configurar requestBody con campos específicos y limpiar responses
    paths_to_clean = ["/auth/register", "/auth/login", "/votos/registrar"]
    for path in paths_to_clean:
        if path in openapi_schema.get("paths", {}):
            path_data = openapi_schema["paths"][path]
            for method in ["post", "POST"]:
                if method in path_data:
                    method_data = path_data[method]
                    if "requestBody" in method_data:
                        request_body = method_data["requestBody"]
                        if "content" in request_body:
                            for content_type_key in list(
                                request_body["content"].keys()
                            ):
                                if path == "/votos/registrar":
                                    request_body["content"][content_type_key][
                                        "schema"
                                    ] = {
                                        "type": "object",
                                        "properties": {
                                            "correo": {
                                                "type": "string",
                                                "description": "Correo del usuario",
                                            },
                                            "respuesta": {
                                                "type": "integer",
                                                "description": "Respuesta (1-4)",
                                            },
                                        },
                                        "required": ["correo", "respuesta"],
                                    }
                                else:
                                    request_body["content"][content_type_key][
                                        "schema"
                                    ] = {
                                        "type": "object",
                                        "properties": {
                                            "correo": {
                                                "type": "string",
                                                "description": "Correo electrónico del usuario (@continental.edu.pe)",
                                            },
                                            "contraseña": {
                                                "type": "string",
                                                "description": "Contraseña del usuario",
                                            },
                                        },
                                        "required": ["correo", "contraseña"],
                                    }
                    # Limpiar responses que tienen referencias a schemas
                    if "responses" in method_data:
                        for response_code in list(method_data["responses"].keys()):
                            response = method_data["responses"][response_code]
                            if isinstance(response, dict) and "content" in response:
                                for content_type in list(response["content"].keys()):
                                    if "schema" in response["content"][content_type]:
                                        schema = response["content"][content_type][
                                            "schema"
                                        ]
                                        if "$ref" in schema:
                                            response["content"][content_type][
                                                "schema"
                                            ] = {"type": "object"}

    app.openapi_schema = openapi_schema
    return app.openapi_schema


app.openapi = custom_openapi


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)
