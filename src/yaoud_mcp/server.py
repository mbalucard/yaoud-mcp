"""
服务
"""

from mcp.server.fastmcp import FastMCP
from redis.asyncio import Redis
from yaoud_mcp.configs.service_config import ConfigMCP
from contextlib import asynccontextmanager
from dataclasses import dataclass
from yaoud_mcp.utils.redis_link import RedisManager
from yaoud_mcp.utils.logger_manager import LoggerManager


logger = LoggerManager.get_logger(__name__)


@dataclass
class AppContext:
    redis_client: Redis


@asynccontextmanager
async def app_lifespan(server: FastMCP):
    redis_link = RedisManager()

    try:
        redis_client = await redis_link.get_client()
        await redis_client.ping()
    except Exception:
        logger.exception("MCP Server 初始化失败")
        await redis_link.close()
        raise

    try:
        logger.info("Redis 连接成功")
        yield AppContext(redis_client=redis_client)
    finally:
        await redis_link.close()


mcp = FastMCP(
    "YaoudMCP",
    host=ConfigMCP.HOST,
    port=ConfigMCP.PORT,
    lifespan=app_lifespan,
    stateless_http=False,
    json_response=True,
    # log_level='CRITICAL'
)

