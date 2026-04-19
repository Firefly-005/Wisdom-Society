
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from app.core.config import settings
from app.core.database import engine, Base
from app.api.v1 import auth, clubs, events, checkins, dashboard, recommend, lottery, conflict, governance, websocket

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="智社团 · 智能社团活动协作平台",
    description="基于协同过滤与实时数据的智慧社团管理系统",
    version="3.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router, prefix="/api/v1")
app.include_router(clubs.router, prefix="/api/v1")
app.include_router(events.router, prefix="/api/v1")
app.include_router(checkins.router, prefix="/api/v1")
app.include_router(dashboard.router, prefix="/api/v1")
app.include_router(recommend.router, prefix="/api/v1")
app.include_router(lottery.router, prefix="/api/v1")
app.include_router(conflict.router, prefix="/api/v1")
app.include_router(governance.router, prefix="/api/v1")
app.include_router(websocket.router, prefix="/api/v1")

app.mount("/static", StaticFiles(directory="app/static"), name="static")

@app.get("/")
def root():
    return {"message": "智社团 · 智能社团活动协作平台", "version": "3.0.0", "status": "running"}

@app.get("/health")
def health_check():
    return {"status": "healthy"}

@app.get("/checkin-demo")
async def checkin_demo():
    return FileResponse("app/static/checkin_demo.html")