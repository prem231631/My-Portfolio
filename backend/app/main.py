
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded

from app.api.routes.auth import router as auth_router
from app.api.routes.portfolio import router as portfolio_router
from app.api.routes.admin_portfolio import router as admin_portfolio_router
from app.core.config import settings
from app.core.limiter import limiter

from app.api.routes.admin_skills import router as admin_skills_router

app = FastAPI(
    title=settings.APP_NAME,
    description="Database-driven software engineering portfolio API",
    version="1.0.0",
    debug=settings.DEBUG,
)

# Rate limiting
app.state.limiter = limiter
app.add_exception_handler(
    RateLimitExceeded,
    _rate_limit_exceeded_handler,
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE"],
    allow_headers=["Authorization", "Content-Type"],
)

# API routes
app.include_router(
    auth_router,
    prefix="/api/auth",
    tags=["Authentication"],
)

app.include_router(
    portfolio_router,
    prefix="/api/portfolio",
    tags=["Portfolio"],
)

app.include_router(
    admin_portfolio_router,
    prefix="/api/admin/portfolio",
    tags=["Admin Portfolio"],
)

app.include_router(
    admin_skills_router,
    prefix="/api/admin/portfolio",
    tags=["Admin Skills"],
)


@app.get("/")
def root():
    return {
        "message": "Portfolio API is running",
        "environment": settings.APP_ENV,
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "application": settings.APP_NAME,
    }
