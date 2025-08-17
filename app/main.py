from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.openapi.utils import get_openapi
from app.core.config import settings
from app.api.v1.routers import auth_routers, cats_routers, missions_routers

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)

def custom_openapi():
    if app.openapi_schema:
        return app.openapi_schema
    openapi_schema = get_openapi(
        title='Spy Cat Agency API',
        version="1.0.0",
        description="API docs for Spy Cat Agency project",
        routes=app.routes
    )
    openapi_schema["components"]['securitySchemes'] = {
        "BearerAuth":{
            "type":"http",
            "scheme":"bearer",
            "bearerFormat": "JWT"
        }
    }

    for path in openapi_schema["paths"]:
        for method in openapi_schema["paths"][path]:
            openapi_schema["paths"][path][method]["security"] = [{"BearerAuth": []}]
    app.openapi_schema = openapi_schema
    return app.openapi_schema

app.openapi = custom_openapi

app.include_router(auth_routers.router)
app.include_router(cats_routers.router)
app.include_router(missions_routers.router)

@app.get("/")
def home():
    return {"status": "ok", "name": settings.APP_NAME}












