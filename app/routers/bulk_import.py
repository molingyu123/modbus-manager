# app/routers/bulk_import.py
from fastapi import APIRouter, Depends, UploadFile, File
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.models.data_point import DataPoint
from app.schemas.data_point import DataPointCreate
import csv
import json
from io import StringIO

router = APIRouter()


@router.post("/bulk-import")
async def bulk_import_data_points(
        file: UploadFile = File(...),
        device_id: int = None,  # 可选，如果文件里没带 device_id 则使用此参数
        db: AsyncSession = Depends(get_db)
):
    content = await file.read()
    content_str = content.decode("utf-8")

    data_points = []

    if file.filename.endswith(".csv"):
        csv_reader = csv.DictReader(StringIO(content_str))
        for row in csv_reader:
            dp = DataPointCreate(
                device_id=device_id or int(row.get("device_id")),
                name=row["name"],
                register_type=row["register_type"],
                address=int(row["address"]),
                count=int(row.get("count", 1)),
                data_type=row.get("data_type", "int16"),
                scale=float(row.get("scale", 1.0)),
                unit=row.get("unit", ""),
                enabled=bool(row.get("enabled", True))
            )
            data_points.append(dp)
    elif file.filename.endswith(".json"):
        data = json.loads(content_str)
        for item in data:
            dp = DataPointCreate(
                device_id=device_id or item["device_id"],
                **item
            )
            data_points.append(dp)

    # 批量写入
    for dp in data_points:
        db_dp = DataPoint(**dp.dict())
        db.add(db_dp)
    await db.commit()

    return {"message": f"成功导入 {len(data_points)} 个数据点", "count": len(data_points)}