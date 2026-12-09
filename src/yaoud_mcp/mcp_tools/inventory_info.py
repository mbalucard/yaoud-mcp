"""
库存相关工具
    - get_inventory_data: 获取库存信息
"""

from mcp.server.fastmcp import Context
from yaoud_mcp.mcp_tools.auth import resolve_auth
from yaoud_mcp.server import mcp
from typing import Any, Optional, List, Annotated, Dict
from pydantic import Field
from yaoud_mcp.api.virtue_bright.bi import inventory_report
from yaoud_mcp.erp_tools.data_process import inventory_data_process


@mcp.tool(
    name="get_inventory_data",
    title="获取库存信息",
    description="根据商品编码获取库存信息",
    structured_output=True
)
async def get_inventory_data(
    ctx: Context,
    current: Annotated[int, Field(description="当前页码")] = 1,
    size: Annotated[int, Field(description="每页条数")] = 10,
    goods_codes: Annotated[List[str], Field(description="商品编码列表")] = [],
    goods_mnemonic_code: Annotated[Optional[str],
                                   Field(description="商品助记码")] = None,
    shop_type: Annotated[List[str], Field(description="门店类型列表")] = [],
    warehouse_id: Annotated[List[str], Field(description="仓库ID列表")] = [],
    is_summary: Annotated[bool, Field(description="是否汇总")] = True,
) -> str | Dict[str, Any]:
    """
    获取库存信息
    """
    auth = await resolve_auth(ctx)
    authorization = auth.get("authorization")
    if not authorization:
        return auth
    tenant_id = auth.get("currentStatus")['tenantId']
    result = await inventory_report(
        authorization=authorization,
        tenant_id=tenant_id,
        current=current,
        size=size,
        codes=goods_codes,
        mnemonic_code=goods_mnemonic_code,
        shop_type=shop_type,
        warehouse_id=warehouse_id,
        is_summary=is_summary,
    )
    data = result.get('data')
    if isinstance(data, dict):
        records = data.get('records')
        if isinstance(records, List) and records:
            inventory_list = inventory_data_process(
                records, is_summary=is_summary)
            total_summary = data.get('totalSummary')
            pags = data.get('pages')
            total = data.get('total')
            inventory_info = {
                "status": "success",
                "data": inventory_list,
                "total_summary": total_summary,
                "page_info": {
                    "current": current,
                    "size": size,
                    "pages": pags,
                    "total": total,
                }
            }
            return inventory_info
        else:
            return {"status": "success", "data": []}
    elif isinstance(data, str):
        res_json = {"status": "error",
                    "message": f"{result.get('msg')},{data}"}
    else:
        res_json = {"status": "error",
                    "message": "未找到库存信息"}
    return res_json
