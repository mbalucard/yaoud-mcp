"""
ERP系统工具
    - change_organ: 切换机构
    - get_main_organ: 获取主机构列表
    - login_erp: 登录ERP系统
"""
import json
from typing import Optional
from utils.logger_manager import LoggerManager
from utils.redis_link import RedisManager
from yaoud_mcp.api.virtue_bright.infra import switch_organ, switch_system, get_organ_list
from yaoud_mcp.erp_tools.auth_tool import get_auth_data, logout_auth

logger = LoggerManager.get_logger(name="sys_tool")
r_link = RedisManager()


async def change_organ(
        username: Optional[str],
        authorization: Optional[str],
        organ_id: Optional[int] = None,) -> dict:
    """
    切换机构
    Args:
        username: 用户名
        authorization: 授权信息
        organ_id: 节点ID, 与企业ID一一对应
    Returns:
        dict: 授权信息
    """
    r = await r_link.get_client()
    key = f"auth_{username}"
    if await r.exists(key):
        organ_data = await switch_organ(authorization, organ_id)
        if organ_data['ok']:
            auth_data = await r.get(key)
            auth_data = json.loads(auth_data)
            auth_data['currentStatus']['organId'] = organ_data['data']['organId']
            auth_data['currentStatus']['enterpriseId'] = organ_data['data']['enterpriseId']
            ttl = await r.ttl(key)
            await r.set(key, json.dumps(auth_data), ex=ttl)
            return auth_data
        else:
            return organ_data
    else:
        return {"error": "用户未登录"}


async def get_main_organ(
        authorization: str,
        tenant_id: Optional[int] = None) -> dict:
    """
    获取主机构列表
    Args:
        authorization: 授权信息
        tenant_id: 租户ID
    Returns:
        dict: 主机构列表
    """
    organ_response = await get_organ_list(authorization=authorization, tenant_id=tenant_id)
    if organ_response['ok']:
        organ_data = organ_response['data']
        organ_list = []
        for item in organ_data:
            item_dict = {
                "enterpriseId": item.get('enterpriseId'),
                "enterpriseName": item.get('enterpriseName'),
                "id": item.get('id'),
                "code": item.get('code'),
                "name": item.get('name'),
                "bizType": item.get('bizType'),  # 业务类型
                "typeName": item.get('typeName'),
            }
            organ_list.append(item_dict)
        return organ_list
    else:
        return {"error": "获取机构失败"}


async def login_erp(
        username: Optional(str),
        password: Optional(str),
        organ_id: Optional(str) = None,):
    """
    登录ERP系统
    Args:
        username: 用户名
        password: 密码
        organ_id: 机构ID
    Returns:
        dict: 授权信息
    """
    auth = await get_auth_data(username, password)
    if not auth.get("auth"):
        return {"error": auth.get('message') or "登录失败"}
    authorization = auth.get("auth").get("authorization")
    current_status = auth.get("currentStatus")
    resource = auth.get("resource")
    tenant_id = current_status.get("tenantId")
    # 切换至ERP系统
    if current_status.get("systemId") != 1:
        response = await switch_system(authorization)
        if response['ok']:
            out_mes = await logout_auth(
                username=username,
                authorization=authorization,
                tenant_id=tenant_id
            )
            logger.info(f"退出ERP系统日志信息:{out_mes}")
            auth = await get_auth_data(username, password)
            authorization = auth.get("auth").get("authorization")
            current_status = auth.get("currentStatus")
        else:
            logger.error(f"切换系统失败,mes:{response}")

    # 切换至指定机构
    if not organ_id:
        organ_list = await get_main_organ(
            authorization=authorization,
            tenant_id=tenant_id
        )
        if isinstance(organ_list, list) and organ_list:
            organ_ids = [item.get("id")
                         for item in organ_list if item.get("bizType") == 2]
            if organ_ids:
                organ_id = int(organ_ids[0])

    if current_status.get("organId") != organ_id:
        if organ_id in resource.get("organIds"):
            response = await change_organ(username, authorization, organ_id)
            logger.info(f"切换机构成功,mes:{response}")
            authorization = response.get("auth").get("authorization")
            current_status = response.get("currentStatus")
            resource = response.get("resource")
        else:
            logger.error(f"用户ERP系统资源中不存在该机构ID,mes:{organ_id}")
    return {
        "authorization": authorization,
        "currentStatus": current_status,
        "resource": resource,
    }
