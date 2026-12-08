"""
商品信息
"""

import json
from mcp.server.fastmcp import Context
from yaoud_mcp.mcp_tools.auth import resolve_auth
from yaoud_mcp.server import mcp
from typing import Any, Optional, List, Annotated
from pydantic import Field
from yaoud_mcp.api.virtue_bright.product.bs import goods_page_list
from yaoud_mcp.erp_tools.data_process.goods_data import goods_data_process


@mcp.tool(
    name='get_goods_info',
    title='获取商品信息',
    description='根据商品通用名称、生产商、许可证号、商品编码、商品名称、商品条码获取商品信息',
    structured_output=True
)
async def get_goods_info(
    ctx: Context,
    common_name: Annotated[Optional[str], Field(description="商品通用名称")] = None,
    producer: Annotated[Optional[str], Field(description="生产企业")] = None,
    license_number: Annotated[Optional[str], Field(description="许可证号")] = None,
    goods_code: Annotated[Optional[str], Field(description="商品编码")] = None,
    goods_name: Annotated[Optional[str], Field(description="商品名称")] = None,
    goods_barcode: Annotated[Optional[str], Field(description="商品条码")] = None,
    current: Annotated[int, Field(description="当前页码")] = 1,
    size: Annotated[int, Field(description="每页条数")] = 10,
) -> str | dict[str, Any]:
    """
        获取商品信息
        Args:
            common_name: 商品通用名称
            producer: 生产企业
            license_number: 许可证号
            goods_code: 商品编码
            goods_name: 商品名称
            goods_barcode: 商品条码
            current: 当前页码
            size: 每页条数
        Returns:
            dict: 商品信息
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
