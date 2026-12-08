"""
角色管理
    - 获取企业模块树: get_bloc_enterprise_tree
"""

from httpx import AsyncClient

from configs.api_config import yaoud_env
from yaoud_mcp.api.virtue_bright.general_tools import timestamp

base_url = f"{yaoud_env['url']}/infra/role"
TTL = yaoud_env["timeout"]

async def get_bloc_enterprise_tree(authorization: str) -> dict:
    url = f"{base_url}/getBlocEnterpriseTree"
    headers = {
        "Authorization": authorization,
        "client-tom": "Y",
    }
    params = {
        "_t": timestamp()
    }
    async with AsyncClient() as client:
        response = await client.get(url, headers=headers, params=params, timeout=TTL)
    return response.json()


if __name__ == "__main__":
    import asyncio
    auth = "Bearer new_77741937-394d-46c3-a07c-19299058070a"
    result = asyncio.run(get_bloc_enterprise_tree(auth))
    print(result)