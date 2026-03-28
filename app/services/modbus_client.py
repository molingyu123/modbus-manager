import asyncio
from pymodbus.client import AsyncModbusTcpClient
from loguru import logger

class ModbusClientPool:
    _clients = {}  # device_id -> client

    @classmethod
    async def get_client(cls, device_id: int, ip: str, port: int = 502, slave_id: int = 1):
        if device_id not in cls._clients:
            client = AsyncModbusTcpClient(ip, port=port)
            cls._clients[device_id] = {
                "client": client,
                "slave_id": slave_id,
                "connected": False
            }
        return cls._clients[device_id]

    @classmethod
    async def read_holding_registers(cls, device_id: int, address: int, count: int = 1):
        pool_item = await cls.get_client(device_id, ... )  # 实际使用时传入 ip 等
        client_obj = pool_item["client"]
        if not pool_item["connected"]:
            try:
                await asyncio.wait_for(client_obj.connect(), timeout=5.0)
                pool_item["connected"] = True
            except asyncio.TimeoutError:
                logger.error(f"设备 {device_id} 连接超时")
                return None

        try:
            result = await asyncio.wait_for(
                client_obj.read_holding_registers(address, count, slave=pool_item["slave_id"]),
                timeout=3.0
            )
            if result.isError():
                return None
            return result.registers
        except Exception as e:
            logger.error(f"读取失败 device={device_id} error={e}")
            pool_item["connected"] = False
            return None

    @classmethod
    async def close_all(cls):
        for item in cls._clients.values():
            if item["connected"]:
                item["client"].close()