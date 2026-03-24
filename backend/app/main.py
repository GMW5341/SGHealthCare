from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.database import init_db
from app.routers import dart, financials, contracts, simulation, valuation, guardrail, benchmark, events


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    yield


app = FastAPI(
    title="SG Healthcare Valuation Engine",
    description="에스지헬스케어(398120) 전용 밸류에이션 분석 API",
    version="2.1.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(dart.router, prefix="/api/dart", tags=["DART"])
app.include_router(financials.router, prefix="/api", tags=["Financials"])
app.include_router(contracts.router, prefix="/api", tags=["Contracts"])
app.include_router(simulation.router, prefix="/api", tags=["Simulation"])
app.include_router(valuation.router, prefix="/api", tags=["Valuation"])
app.include_router(guardrail.router, prefix="/api/guardrail", tags=["Guardrail"])
app.include_router(benchmark.router, prefix="/api", tags=["Benchmark"])
app.include_router(events.router, prefix="/api", tags=["Events"])


@app.get("/api/health")
async def health_check():
    return {"status": "ok", "disclaimer": "본 앱은 투자 자문이 아닙니다. 투자 판단의 최종 책임은 사용자에게 있습니다."}
