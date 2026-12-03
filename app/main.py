from pathlib import Path
from fastapi import FastAPI, status
from .usuarios.router import router as router_usuarios
from .sesiones.router import router as router_sesiones
from .libros.router import router as router_libros
from .bitacoras.router import router as router_bitacoras
from .apuntes.router import router as router_apuntes
from .admin.router import router as router_admin
from .core.exceptions import AppError
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles


app = FastAPI()
app.include_router(router_usuarios)
app.include_router(router_sesiones)
app.include_router(router_libros)
app.include_router(router_bitacoras)
app.include_router(router_apuntes)
app.include_router(router_admin)


@app.exception_handler(AppError)
def handle_app_error(request, exc: AppError):
    return JSONResponse(status_code=exc.status_code, content={"detail": exc.mensaje})

@app.exception_handler(Exception)
def global_handler(request, exc: Exception):
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"detail": "Algo muy malo ocurrio de la parte del servidor"},
    )


FRONTEND_DIR = Path(__file__).resolve().parent.parent / "frontend"
if FRONTEND_DIR.is_dir():
    app.mount(path="/app", app=StaticFiles(directory=FRONTEND_DIR, html=True), name="frontend")