import os
from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from starlette.middleware.sessions import SessionMiddleware

BASE_DIR = Path(__file__).resolve().parent

load_dotenv(BASE_DIR.parent / ".env")

from app.database import engine, Base
import app.models

from app.routers import auth
from app.routers.users import router as users_router
from app.routers.groups import router as groups_router
from app.routers.expenses import router as expenses_router
from app.routers.balances import router as balances_router
from app.routers.organizations import router as organizations_router

Base.metadata.create_all(bind=engine)

app = FastAPI(title="SplitPay")

app.add_middleware(
    SessionMiddleware,
    secret_key=os.environ["SPLITPAY_SESSION_SECRET"],
    same_site="lax",
    https_only=os.getenv("HTTPS_ONLY", "false").lower() == "true"
)

app.mount(
    "/static",
    StaticFiles(directory=BASE_DIR / "static"),
    name="static"
)

templates = Jinja2Templates(
    directory=BASE_DIR / "templates"
)

app.include_router(auth.router)
app.include_router(users_router)
app.include_router(groups_router)
app.include_router(expenses_router)
app.include_router(balances_router)
app.include_router(organizations_router)
@app.get("/", response_class=HTMLResponse, include_in_schema=False)
def home(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={}
    )

@app.get("/robots.txt", include_in_schema=False)
def robots():
    return FileResponse(
        BASE_DIR / "static" / "robots.txt",
        media_type="text/plain"
    )


@app.get("/sitemap.xml", include_in_schema=False)
def sitemap():
    return FileResponse(
        BASE_DIR / "static" / "sitemap.xml",
        media_type="application/xml"
    )