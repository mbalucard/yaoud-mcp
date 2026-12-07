"""
API配置
    - deming_uat_env: 德铭UAT环境配置
    - deming_env: 德铭生产环境配置
"""
import os
import dotenv

dotenv.load_dotenv()


yaoud_env = {
    "url": os.getenv("YAOUD_PRODUCTION_URL"),
    "public_key": os.getenv("YAOUD_PUBLIC_KEY"),
    "timeout": 20,
}


if __name__ == '__main__':
    print(yaoud_env["url"])
    print(yaoud_env["public_key"])
