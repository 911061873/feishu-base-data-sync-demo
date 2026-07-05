import json
import os
from pathlib import Path
from typing import Any

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import ValidationError

from backend.models import ConnectorRequest, RecordsParams


PROJECT_ROOT = Path(__file__).resolve().parent.parent
FRONTEND_DIST = PROJECT_ROOT / "dist"

app = FastAPI(title="测试服务")
app.mount(
    "/assets",
    StaticFiles(directory=FRONTEND_DIST / "assets", check_dir=False),
    name="frontend-assets",
)


@app.get("/")
async def root() -> dict[str, str]:
    """返回测试服务状态。"""
    return {"message": "测试服务运行正常"}


@app.get("/health")
async def health() -> dict[str, str]:
    """提供健康检查接口。"""
    return {"status": "ok"}


@app.get("/meta.json")
async def meta() -> dict[str, Any]:
    """返回数据连接器元信息，并允许通过环境变量覆盖配置页面地址。"""
    metadata: dict[str, Any] = json.loads(
        (PROJECT_ROOT / "meta.json").read_text(encoding="utf-8")
    )
    config_ui_uri = os.getenv("DATA_SOURCE_CONFIG_UI_URI", "").strip()
    if config_ui_uri:
        metadata["extraData"]["dataSourceConfigUiUri"] = config_ui_uri
    return metadata


@app.get("/dataSyncConfig", response_class=FileResponse)
async def data_sync_config() -> FileResponse:
    """返回数据同步配置页面。"""
    return FileResponse(
        FRONTEND_DIST / "index.html",
        media_type="text/html; charset=utf-8",
    )


@app.post("/api/table_meta")
async def table_meta(_: ConnectorRequest) -> dict[str, Any]:
    """返回测试数据表的字段结构。"""
    return {
        "code": 0,
        "msg": "",
        "data": {
            "tableName": "测试数据表",
            "fields": [
                {
                    "fieldID": "fid_id",
                    "fieldName": "ID",
                    "fieldType": 1,
                    "isPrimary": True,
                    "description": "测试记录唯一标识",
                },
                {
                    "fieldID": "fid_name",
                    "fieldName": "名称",
                    "fieldType": 1,
                    "isPrimary": False,
                },
                {
                    "fieldID": "fid_amount",
                    "fieldName": "金额",
                    "fieldType": 8,
                    "isPrimary": False,
                },
                {
                    "fieldID": "fid_enabled",
                    "fieldName": "是否启用",
                    "fieldType": 7,
                    "isPrimary": False,
                },
                {
                    "fieldID": "fid_created_at",
                    "fieldName": "创建时间",
                    "fieldType": 5,
                    "isPrimary": False,
                },
            ],
        },
    }


@app.post("/api/records")
async def records(request: ConnectorRequest) -> dict[str, Any]:
    """解析分页参数并返回测试记录。"""
    try:
        params = RecordsParams.model_validate_json(request.params)
    except (ValidationError, ValueError):
        return error_response(
            1254400,
            "数据源配置或分页参数不合法",
            "Invalid datasource or pagination parameters",
        )

    return build_records_response(params.pageToken, params.maxPageSize)


def build_records_response(page_token: str | None, page_size: int) -> dict[str, Any]:
    """构造支持分页的测试记录响应。"""
    records = [
        {
            "primaryID": "record_001",
            "data": {
                "fid_id": "001",
                "fid_name": "测试记录 A",
                "fid_amount": 99.5,
                "fid_enabled": True,
                "fid_created_at": 1783216800000,
            },
        },
        {
            "primaryID": "record_002",
            "data": {
                "fid_id": "002",
                "fid_name": "测试记录 B",
                "fid_amount": 120,
                "fid_enabled": False,
                "fid_created_at": 1783220400000,
            },
        },
    ]

    if page_size < 1:
        return error_response(
            1254400,
            "maxPageSize 必须大于 0",
            "maxPageSize must be greater than 0",
        )

    start = {"": 0, "page_2": 1}.get(page_token or "")
    if start is None:
        return error_response(1254400, "pageToken 不合法", "Invalid pageToken")

    page_records = records[start : start + page_size]
    has_more = start + len(page_records) < len(records)
    return {
        "code": 0,
        "msg": "",
        "data": {
            "nextPageToken": "page_2" if has_more else "",
            "hasMore": has_more,
            "records": page_records,
        },
    }


def error_response(code: int, zh: str, en: str) -> dict[str, Any]:
    """构造协议要求的双语错误响应。"""
    return {
        "code": code,
        "msg": json.dumps({"zh": zh, "en": en}, ensure_ascii=False),
        "data": {},
    }
