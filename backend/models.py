from pydantic import BaseModel


class ConnectorRequest(BaseModel):
    """飞书数据连接器请求。"""

    params: str
    context: str


class RecordsParams(BaseModel):
    """记录接口 params 字段中的分页参数。"""

    datasourceConfig: str
    transactionID: str
    pageToken: str = ""
    maxPageSize: int
