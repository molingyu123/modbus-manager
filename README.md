# Modbus 数据采集管理系统

基于 FastAPI + pymodbus + PostgreSQL（TimescaleDB）的工业数据采集平台。

## 功能
- Modbus TCP 设备配置
- 寄存器数据点映射配置
- 定时采集任务管理
- 数据自动解析并写入数据库
- REST API + Swagger 文档（管理界面基础）

## 启动方式（推荐）
```bash
docker-compose up --build