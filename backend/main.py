"""FastAPI app entrypoint. All routes are mounted under /api."""
from contextlib import asynccontextmanager

from fastapi import APIRouter, FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from starlette.middleware.cors import CORSMiddleware

import config
import db
import auth
from routers import answers, progress, questions, subjects


@asynccontextmanager
async def lifespan(app: FastAPI):
    if config.AUTH_REQUIRED and (config.MONGO_URL == "mock" or not config.PASSWORD_HASH or len(config.SESSION_SECRET) < 32 or len(config.ADMIN_TOKEN) < 32):
        raise RuntimeError("Hosted mode requires persistent MongoDB and configured login and owner credentials")
    database = db.connect()
    await database.marking_requests.create_index("request_id", unique=True)
    await database.user_answers.create_index("id", unique=True)
    # The mock DB is in-memory and empties on restart, so re-seed it from the authored
    # pool files each boot. A real (Railway) DB persists, so it's seeded once via
    # scripts/load_pool.py instead.
    if config.MONGO_URL == "mock" or await database.questions.count_documents({}) == 0:
        from services.pools import seed_all, setup_generator_topics

        await seed_all(database)
        await setup_generator_topics(database)
    yield
    await db.close()


app = FastAPI(title="UK GCSE & A-Level Study App API", lifespan=lifespan,
              docs_url=None if config.AUTH_REQUIRED else "/docs",
              redoc_url=None if config.AUTH_REQUIRED else "/redoc",
              openapi_url=None if config.AUTH_REQUIRED else "/openapi.json")


@app.middleware("http")
async def protect_student_data(request: Request, call_next):
    path = request.url.path
    public = path in ("/api/health", "/api/auth/login", "/api/auth/session")
    owner_route = path.startswith("/api/admin/")
    if path.startswith("/api/") and not public and not owner_route and request.method != "OPTIONS" and not auth.authenticated(request):
        return JSONResponse({"detail": "Please sign in to use the study app."}, status_code=401)
    response = await call_next(request)
    if path.startswith("/api/"):
        response.headers["Cache-Control"] = "no-store"
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["Referrer-Policy"] = "same-origin"
    response.headers["X-Frame-Options"] = "DENY"
    return response

# CORS: explicit origins for deployed frontends + any localhost port in dev.
# Never "*" with credentials (the original misconfiguration).
app.add_middleware(
    CORSMiddleware,
    allow_origins=config.CORS_ORIGINS,
    allow_origin_regex=config.CORS_LOCALHOST_REGEX,
    allow_methods=["*"],
    allow_headers=["*"],
    allow_credentials=True,
)

api = APIRouter(prefix="/api")


@api.get("/")
async def root():
    return {"message": "UK GCSE & A-Level Study App API"}


@api.get("/health")
async def health():
    return {"status": "ok"}


api.include_router(subjects.router)
api.include_router(questions.router)
api.include_router(answers.router)
api.include_router(progress.router)
api.include_router(auth.router)
app.include_router(api)
if config.STATIC_DIR.is_dir():
    from starlette.exceptions import HTTPException as StarletteHTTPException

    class ExpoStaticFiles(StaticFiles):
        async def get_response(self, path, scope):
            try:
                return await super().get_response(path, scope)
            except StarletteHTTPException as error:
                if error.status_code == 404 and not path.startswith("api/") and "." not in path.rsplit("/", 1)[-1]:
                    return await super().get_response(path + ".html", scope)
                raise

    app.mount("/", ExpoStaticFiles(directory=config.STATIC_DIR, html=True), name="web")
