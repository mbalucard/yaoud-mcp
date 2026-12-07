"""
验证工具
    - resolve_auth: 获取认证信息
"""
from mcp.server.fastmcp import Context
from yaoud_mcp.erp_tools.sys_tool import login_erp


async def resolve_auth(ctx: Context) -> dict:
    """
    获取认证信息
    """
    req = ctx.request_context.request
    redis_client = ctx.request_context.lifespan_context.redis_client
    if req is None:
        raise ValueError("仅支持 HTTP 传输读取凭证")
    username = req.headers.get("x-yaoud-username")
    password = req.headers.get("x-yaoud-password")
    organ_id = req.headers.get("x-yaoud-organ_id", None)
    if not username or not password:
        raise ValueError("缺少 X-Yaoud-Username / X-Yaoud-Password")
    auth_data = await login_erp(
        username=username, password=password, organ_id=organ_id)
    return auth_data
