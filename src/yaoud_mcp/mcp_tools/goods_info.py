"""
商品信息
"""

import json
from mcp.server.fastmcp import Context
from yaoud_mcp.mcp_tools.auth import resolve_auth
from yaoud_mcp.server import mcp
from typing import Optional, List
from yaoud_mcp.api.virtue_bright.product.bs import goods_page_list
from yaoud_mcp.erp_tools.data_process.goods_data import goods_data_process


@mcp.tool()
async def get_goods_info(
    ctx: Context,
    common_name: Optional[str] = None,
    producer: Optional[str] = None,
    license_number: Optional[str] = None,
    goods_code: Optional[str] = None,
    goods_name: Optional[str] = None,
    goods_barcode: Optional[str] = None,
    current: int = 1,
    size: int = 10,
):
    """
    获取商品信息
    """
    auth = await resolve_auth(ctx)
    authorization = auth.get("authorization")
    if not authorization:
        return json.dumps(auth)
    tenant_id = auth.get("currentStatus")['tenantId']
    result = await goods_page_list(
        authorization=authorization,
        tenant_id=tenant_id,
        commonName=common_name,
        producer=producer,
        licenseNumber=license_number,
        codes=goods_code,
        name=goods_name,
        barcode=goods_barcode,
        current=current,
        size=size,
    )
    data = result.get('data')
    if isinstance(data, dict):
        records = data.get('records')
        if isinstance(records, List) and records:
            goods_list = goods_data_process(records)
            goods_info = {
                "status": "success",
                "data": goods_list,
                "page_info": {
                    "current": current,
                    "size": size,
                    "pages": data.get('pages'),
                    "total": data.get('total'),
                }
            }
            return goods_info
        else:
            return {"status": "success", "data": []}
    elif isinstance(data, str):
        res_json = {"status": "error",
                    "message": f"{result.get('msg')},{data}"}
    else:
        res_json = {"status": "error",
                    "message": "未找到商品信息"}
    return res_json
