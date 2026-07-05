import uvicorn

from backend.app import app


def main() -> None:
    """在 8081 端口启动测试服务。"""
    uvicorn.run(app, host="0.0.0.0", port=8081)


if __name__ == "__main__":
    main()
