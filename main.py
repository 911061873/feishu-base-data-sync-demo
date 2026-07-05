import os

import uvicorn

from backend.app import app


def main() -> None:
    """在环境变量指定的端口启动测试服务。"""
    port = int(os.getenv("APP_PORT", "8081"))
    uvicorn.run(app, host="0.0.0.0", port=port)


if __name__ == "__main__":
    main()
