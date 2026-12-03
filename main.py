from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from sqladmin import Admin
from sqladmin.authentication import AuthenticationBackend
from starlette.requests import Request
from database import engine
from admin import all_views

from app.routers.documents import router as document_router

# app = FastAPI(
#     title="AI Document Assistant",
#     description="An AI-powered application for asking questions about PDF documents",
#     version="1.0.0"
# )
app = FastAPI(
    title="AI Document Assistant",
    description="An AI-powered application for asking questions about PDF documents",
    version="1.0.0",
    servers=[
        {"url": "/api", "description": "Nginx API"}
    ]
)



app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://72.61.243.55:8080"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# SQLAdmin Authentication
class AdminAuth(AuthenticationBackend):

    async def login(self, request: Request) -> bool:
        form = await request.form()

        if (
            form.get("username") == "admin"
            and form.get("password") == "admin123"
        ):
            request.session.update({"token": "superuser"})
            return True

        return False

    async def logout(self, request: Request) -> bool:
        request.session.clear()
        return True

    async def authenticate(self, request: Request) -> bool:
        return "token" in request.session


# SQLAdmin Setup
admin = Admin(
    app,
    engine,
    authentication_backend=AdminAuth(secret_key="mysecretkey123")
)

for view in all_views:
    admin.add_view(view)


@app.get("/")
def home():
    return {
        "message": "Welcome to AI Document Assistant!",
        "status": "Running successfully"
    }



app.include_router(document_router)



