"""
服务配置
    - ConfigLogFile: 日志文件配置
    - ConfigRedis: Redis配置
    - ConfigAPI: API配置
"""
import os
import dotenv
from configs.general_config import FilePath
from pathlib import Path

dotenv.load_dotenv()


class ConfigLogFile:
    """配置日志文件"""
    LOG_FILE_PATH = Path(FilePath.ROOT_PATH,"logfile/app.log")
    if not os.path.exists(os.path.dirname(LOG_FILE_PATH)):
        os.makedirs(os.path.dirname(LOG_FILE_PATH))
    MAX_BYTES = 5*1024*1024
    BACKUP_COUNT = 3


class ConfigRedis:
    """配置Redis"""
    HOST = os.getenv("REDIS_HOST", "localhost")
    PORT = os.getenv("REDIS_PORT", 6379)
    PASSWORD = os.getenv("REDIS_PASSWORD", None)
    DB = os.getenv("REDIS_DB", 0)
    TIMEOUT = os.getenv("SESSION_TIMEOUT", 300)  # 会话过期时间
    TTL = os.getenv("REDIS_TTL", 3600)  # 会话超时时间

class ConfigMCP:
    """配置MCP"""
    HOST = os.getenv("MCP_HOST", "0.0.0.0")
    PORT = os.getenv("MCP_PORT", 8000)

if __name__ == "__main__":
    print(ConfigRedis.HOST)
