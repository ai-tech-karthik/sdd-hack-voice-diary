from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.database import engine, Base
from app.routers import sessions, diary, persona, summaries, admin, settings

app = FastAPI(title="Wise Diary API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
def startup_event():
    Base.metadata.create_all(bind=engine)

@app.get("/healthz")
def healthz():
    return {"status": "ok"}

app.include_router(sessions.router)
app.include_router(diary.router)
app.include_router(persona.router)
app.include_router(summaries.router)
app.include_router(admin.router)
app.include_router(settings.router)
