"""
机构信息
    - get_warehouse_info: 获取仓库信息
"""

from mcp.server.fastmcp import Context
from yaoud_mcp.mcp_tools.auth import resolve_auth
from yaoud_mcp.server import mcp
from typing import Any, Optional, List, Annotated, Dict
from pydantic import Field
from yaoud_mcp.api.virtue_bright.bi import warehouse_information
from yaoud_mcp.erp_tools.data_process import warehouse_information_data_process


@mcp.tool(
    name="get_warehouse_info",
    title="获取仓库信息",
    description="根据关键字查询启用中的门店仓和企业仓库",
    structured_output=True
)
async def get_warehouse_info(
    ctx: Context,
    keyword: Annotated[str, Field(
        description="门店名称/简称、门店编码、助记码,支持模糊查询")],
    current: Annotated[int, Field(description="当前页码")] = 1,
    size: Annotated[int, Field(description="每页条数")] = 10,

) -> str | Dict[str, Any]:
    """
    获取仓库信息
    """
    auth = await resolve_auth(ctx)
    authorization = auth.get("authorization")
    if not authorization:
        return auth
    tenant_id = auth.get("currentStatus")['tenantId']
    result = await warehouse_information(
        authorization=authorization,
        tenant_id=tenant_id,
        current=current,
        size=size,
        keyword=keyword
    )
    data = result.get("data")
    if isinstance(data, Dict):
        records = data.get("records")
        if records and isinstance(records, List):
            data_list = warehouse_information_data_process(records)
            warehouse_info = {
                "status": "success",
                "data": data_list,
                "page_info": {
                    "current": current,
                    "size": size,
                    "pages": data.get("pages"),
                    "total": data.get("total"),
                }
            }
        else:
            warehouse_info = {"status": "success", "data": []}
    elif isinstance(data, str):
        warehouse_info = {"status": "error",
                          "message": f"{result.get('msg')},{data}"}
    else:
        warehouse_info = {"status": "error", "message": "未找到仓库信息"}
    return warehouse_info
