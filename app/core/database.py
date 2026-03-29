from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker, declarative_base
from sqlalchemy import text
from app.core.config import settings
import logging

logger = logging.getLogger(__name__)

engine = create_async_engine(settings.DATABASE_URL, echo=settings.DEBUG, future=True)
AsyncSessionLocal = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

Base = declarative_base()


async def get_db():
    async with AsyncSessionLocal() as session:
        yield session


async def init_timescale():
    """初始化 TimescaleDB hypertable"""
    async with engine.begin() as conn:
        # 1. 创建扩展
        await conn.execute(text("CREATE EXTENSION IF NOT EXISTS timescaledb;"))

        # 2. 检查是否是 hypertable
        result = await conn.execute(text("""
                                         SELECT EXISTS (SELECT
                                                        FROM timescaledb_information.hypertables
                                                        WHERE hypertable_name = 'collected_data');
                                         """))
        is_hypertable = result.scalar()

        if not is_hypertable:
            # 3. 先删除普通表，重新创建
            await conn.execute(text("DROP TABLE IF EXISTS collected_data CASCADE;"))

            # 4. 创建正确的表结构
            await conn.execute(text("""
                                    CREATE TABLE collected_data
                                    (
                                        timestamp     TIMESTAMPTZ NOT NULL,
                                        device_id     INTEGER     NOT NULL,
                                        data_point_id INTEGER,
                                        parsed_value  FLOAT,
                                        PRIMARY KEY (timestamp, device_id)
                                    );
                                    """))

            # 5. 创建 hypertable
            await conn.execute(text("""
                SELECT create_hypertable('collected_data', 'timestamp');
            """))

            print("✅ TimescaleDB 初始化完成")