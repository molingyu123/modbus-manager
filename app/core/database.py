from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker, declarative_base
from app.core.config import settings
import asyncio

engine = create_async_engine(settings.DATABASE_URL, echo=settings.DEBUG, future=True)
AsyncSessionLocal = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

Base = declarative_base()

async def get_db():
    async with AsyncSessionLocal() as session:
        yield session

async def init_timescale():
    """初始化 TimescaleDB hypertable"""
    async with engine.begin() as conn:
        await conn.execute("CREATE EXTENSION IF NOT EXISTS timescaledb;")
        # 为 collected_data 创建 hypertable（时间戳 + device_id 分片）
        await conn.execute("""
            SELECT create_hypertable('collected_data', 'timestamp', 
                                     if_not_exists => TRUE, 
                                     chunk_time_interval => INTERVAL '1 day');
        """)
        # 压缩策略（大场景必备）
        await conn.execute("""
            ALTER TABLE collected_data SET (timescaledb.compress, timescaledb.compress_segmentby = 'device_id');
        """)
        print("✅ TimescaleDB hypertable 初始化完成")