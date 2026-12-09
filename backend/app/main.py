from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routes import query, upload, youtube, sources


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.sources = {}
    app.state.vector_db = None
    yield


app = FastAPI(title="Insighta API", version="2.0.0", lifespan=lifespan)

# The frontend is deployed separately; API access is public for this demo.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(query.router, prefix="/api", tags=["Query"])
app.include_router(upload.router, prefix="/api", tags=["Upload"])
app.include_router(youtube.router, prefix="/api", tags=["YouTube"])
app.include_router(sources.router, prefix="/api", tags=["Sources"])


@app.get("/api/health")
def health_check():
    return {"status": "ok", "message": "Insighta API running"}
