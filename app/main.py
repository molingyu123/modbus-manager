from fastapi import FastAPI
from contextlib import asynccontextmanager
from app.core.database import engine, Base, init_timescale
from app.core.scheduler import scheduler, load_existing_tasks
from app.routers import devices, data_points, tasks, data
from prometheus_fastapi_instrumentator import Instrumentator


@asynccontextmanager
async def lifespan(app: FastAPI):
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    await init_timescale()

    scheduler.start()
    await load_existing_tasks()

    print("✅ 大场景 Modbus Manager 已启动（支持 500+ 设备）")

    yield

    scheduler.shutdown()


app = FastAPI(title="Modbus 数据采集管理系统 - 大场景版", lifespan=lifespan)

# 将 Instrumentator 移到外面，在应用启动前添加
Instrumentator().instrument(app).expose(app)

app.include_router(devices.router, prefix="/api/devices", tags=["设备管理"])
app.include_router(data_points.router, prefix="/api/data-points", tags=["数据点管理"])
app.include_router(tasks.router, prefix="/api/tasks", tags=["采集任务"])
app.include_router(data.router, prefix="/api/data", tags=["数据查询"])


@app.get("/")
async def root():
    return {"message": "Modbus Manager 已启动！访问 /docs 查看管理界面"}