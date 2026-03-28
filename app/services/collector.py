from sqlalchemy import insert
from app.core.database import AsyncSessionLocal
from app.models.data_point import DataPoint
from app.models.collected_data import CollectedData
from app.models.device import Device
from app.models.task import CollectionTask
from app.services.modbus_client import ModbusClientPool
from app.utils.helpers import parse_modbus_value
from loguru import logger
import asyncio
from sqlalchemy.sql import func

async def collect_task(task_id: int):
    async with AsyncSessionLocal() as db:
        task = await db.get(CollectionTask, task_id)
        if not task or not task.enabled:
            return

        device = await db.get(Device, task.device_id)
        if not device:
            return

        # 一次性查询所有启用数据点
        data_points = (await db.execute(
            db.query(DataPoint).filter(
                DataPoint.device_id == device.id,
                DataPoint.enabled == True
            )
        )).scalars().all()

        if not data_points:
            return

        # 并行读取所有寄存器
        tasks = [
            ModbusClientPool.read_holding_registers(
                device.id, dp.address, dp.count
            ) for dp in data_points
        ]
        raw_results = await asyncio.gather(*tasks, return_exceptions=True)

        # 批量准备插入数据
        insert_values = []
        for dp, raw in zip(data_points, raw_results):
            if isinstance(raw, Exception) or raw is None:
                continue
            value = parse_modbus_value(raw, dp.data_type, dp.scale)
            if value is not None:
                insert_values.append({
                    "device_id": device.id,
                    "data_point_id": dp.id,
                    "parsed_value": value
                })

        # 单次批量写入（性能关键）
        if insert_values:
            stmt = insert(CollectedData).values(insert_values)
            await db.execute(stmt)
            await db.commit()

        # 更新设备状态
        device.last_seen = func.now()
        await db.commit()

        logger.info(f"任务 {task_id} 完成，写入 {len(insert_values)} 条数据")