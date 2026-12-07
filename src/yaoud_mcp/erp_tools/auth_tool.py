"""
登录相关工具集
    - get_auth_data: 获取授权信息
    - logout_auth: 退出登录
"""
import json
import os
from typing import Optional
from yaoud_mcp.utils.redis_link import RedisManager
from yaoud_mcp.api.virtue_bright.auth import get_authorization, logout
from yaoud_mcp.utils.logger_manager import LoggerManager
from dotenv import load_dotenv

load_dotenv()
logger = LoggerManager.get_logger(name="auth_tool")

r_link = RedisManager()


async def get_auth_data(username: str, password: str) -> dict:
    """
    获取药德系统的授权信息
    Args:
        username: 用户名
        password: 密码
    Returns:
        dict: 授权信息
    """

    r = await r_link.get_client()

    key = f"auth_{username}"
    if await r.exists(key):
        data = await r.get(key)
        data = json.loads(data)
        data['auth']['expires_in'] = await r.ttl(key)
        return data
    else:
        auth = await get_authorization(username, password)
        if auth.get('auth'):
            await r.set(key, json.dumps(auth), ex=auth['auth']['expires_in'])

        return auth


async def logout_auth(
        username: str,
        authorization: str,
        tenant_id: Optional[int] = None):
    """
    退出登录
    Args:
        username: 用户名
        authorization: 授权信息
        tenant_id: 租户ID
    Returns:
        dict: 退出登录结果
    """
    r = await r_link.get_client()
    key = f"auth_{username}"
    if await r.exists(key):
        response = await logout(authorization, tenant_id)
        if response['ok']:
            await r.delete(key)
            return response
        else:
            return response
    else:
        return {"error": "用户未登录"}

