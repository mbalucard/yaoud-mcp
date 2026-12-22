"""
人员相关工具
    - 
"""

from mcp.server.fastmcp import Context
from yaoud_mcp.mcp_tools.auth import resolve_auth
from yaoud_mcp.server import mcp
from typing import Any, List, Annotated, Dict
from pydantic import Field
from yaoud_mcp.api.virtue_bright.infra import get_employee_list
from yaoud_mcp.erp_tools.data_process import employee_data_process

#! 还未构建文档


@mcp.tool(
    name="get_brief_employee_list",
    title="员工简易信息列表",
    description="可根据人员姓名(支持模糊查询)，编号，账号，电话获取人员简易信息列表",
    structured_output=True
)
async def get_brief_employee_list(
    ctx: Context,
    keyword: Annotated[str, Field(
        description="人员姓名(支持模糊查询)，编号，账号，电话")],
) -> str | Dict[str, Any]:
    """
    获取员工简易信息列表
    Args:
        ctx: Context
        keyword: 人员姓名(支持模糊查询)，编号，账号，电话
    Returns:
        员工简易信息列表
    """
    auth = await resolve_auth(ctx)
    authorization = auth.get("authorization")
    if not authorization:
        return auth
    tenant_id = auth.get("currentStatus")['tenantId']
    result = await get_employee_list(
        authorization=authorization,
        tenant_id=tenant_id,
        keyword=keyword
    )
    data = result.get('data')
    if data and isinstance(data, List):
        data_list = employee_data_process(data)
        employee_info = {
            "status": "success",
            "data": data_list,
            "paage_info": {"total": len(data_list)}
        }
        return employee_info
    elif isinstance(data, str):
        res_json = {"status": "error",
                    "message": f"{result.get('msg')},{data}"}
    else:
        res_json = {"status": "error",
                    "message": "未找到员工信息"}
    return res_json
