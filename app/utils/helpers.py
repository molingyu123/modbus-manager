# app/utils/helpers.py
import struct
from loguru import logger

def parse_modbus_value(registers: list, data_type: str, scale: float = 1.0, byteorder: str = "big") -> float | None:
    """
    支持不同设备不同数据种类
    """
    if not registers:
        return None
    try:
        if data_type == "int16":
            value = struct.unpack(">h", struct.pack(">H", registers[0]))[0]
        elif data_type == "uint16":
            value = registers[0]
        elif data_type == "int32":
            value = struct.unpack(">i", struct.pack(">HH", registers[0], registers[1]))[0]
        elif data_type == "uint32":
            value = struct.unpack(">I", struct.pack(">HH", registers[0], registers[1]))[0]
        elif data_type == "float32":
            value = struct.unpack(">f", struct.pack(">HH", registers[0], registers[1]))[0]
        elif data_type == "float64":
            value = struct.unpack(">d", struct.pack(">HHHH", registers[0], registers[1], registers[2], registers[3]))[0]
        elif data_type == "bool":
            value = 1 if registers[0] != 0 else 0
        elif data_type == "string":
            # 简单字符串处理（2个寄存器 = 4字节）
            bytes_data = struct.pack(">HH", registers[0], registers[1])
            value = bytes_data.decode("ascii", errors="ignore").strip()
            return value  # string 类型直接返回字符串，不乘 scale
        else:
            value = registers[0]

        # 应用缩放（string 类型跳过）
        if data_type != "string":
            value = float(value) * scale

        return value
    except Exception as e:
        logger.error(f"解析失败 data_type={data_type} registers={registers} error={e}")
        return None