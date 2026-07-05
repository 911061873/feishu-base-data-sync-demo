# 飞书数据连接器测试服务

用于联调飞书多维表格数据连接器的示例项目，包含：

- FastAPI 实现的连接器元信息、表结构和分页记录接口
- React + TypeScript + Ant Design 实现的数据同步配置页面
- `@lark-base-open/connector-api` 前端 SDK 集成
- Vite 前端生产构建与 FastAPI 静态资源托管

## 环境要求

- Python 3.12+
- [uv](https://docs.astral.sh/uv/)
- Node.js 20+
- pnpm 11+

## 项目结构

```text
.
├── backend/
│   ├── app.py             # FastAPI 应用、路由和测试数据
│   └── models.py          # 数据连接器请求模型
├── frontend/
│   ├── index.html         # Vite 页面入口
│   └── src/
│       ├── App.tsx        # 数据同步配置页面
│       ├── App.css
│       └── main.tsx
├── dist/                  # 前端构建产物，不提交到 Git
├── main.py                # 服务启动入口
├── meta.json              # 飞书数据连接器元信息
├── package.json           # 前端依赖和命令
└── pyproject.toml         # Python 项目配置
```

## 安装依赖

```bash
uv sync
pnpm install
```

## 构建前端

```bash
pnpm build
```

构建结果会写入 `dist/`。FastAPI 通过 `/dataSyncConfig` 和 `/assets/*` 提供这些文件，因此首次启动和每次修改前端后都需要重新构建。

## 启动服务

```bash
uv run python main.py
```

服务默认监听 `0.0.0.0:8081`。

可以通过 `APP_PORT` 修改监听端口：

```bash
APP_PORT=9000 uv run python main.py
```

## 接口

| 方法 | 路径 | 说明 |
| --- | --- | --- |
| GET | `/health` | 健康检查 |
| GET | `/meta.json` | 数据连接器元信息 |
| GET | `/dataSyncConfig` | 数据同步配置页面 |
| POST | `/api/table_meta` | 获取测试表结构 |
| POST | `/api/records` | 分页获取测试记录 |
| GET | `/docs` | FastAPI 接口文档 |

### 请求表结构

```bash
curl -X POST http://127.0.0.1:8081/api/table_meta \
  -H 'Content-Type: application/json' \
  -d '{"params":"{\"datasourceConfig\":\"{}\"}","context":"{}"}'
```

### 请求记录

`params` 是 JSON 字符串。首次请求的 `pageToken` 为空，后续请求使用上一次响应中的 `nextPageToken`。

```bash
curl -X POST http://127.0.0.1:8081/api/records \
  -H 'Content-Type: application/json' \
  -d '{
    "params":"{\"datasourceConfig\":\"{}\",\"transactionID\":\"tx_1\",\"pageToken\":\"\",\"maxPageSize\":1}",
    "context":"{}"
  }'
```

## 飞书连接器配置

通过环境变量 `DATA_SOURCE_CONFIG_UI_URI` 动态设置配置页面地址。该地址必须是公网可访问的 HTTPS 地址：

```bash
export DATA_SOURCE_CONFIG_UI_URI=https://your-domain.example/dataSyncConfig
uv run python main.py
```

未设置环境变量时，服务使用 `meta.json` 中的默认值。

配置页面需要在飞书数据连接器窗口中打开。直接在普通浏览器访问只能预览页面，无法调用飞书前端 SDK。

## Caddy 反向代理

```caddyfile
your-domain.example {
    encode gzip {
        minimum_length 500
    }

    reverse_proxy 127.0.0.1:8081
}
```

压缩由 Caddy 负责，FastAPI 后端不重复启用 GZip。

## Docker 部署

GitHub Actions 会在代码推送到 `main` 或创建 `v*` 标签时，自动构建 `linux/amd64`、`linux/arm64` 镜像并发布到：

```text
ghcr.io/911061873/feishu-base-data-sync-demo:latest
```

Dockerfile 采用多阶段构建：Node.js 阶段安装前端依赖并生成 `dist/`，最终 Python 镜像只包含运行依赖、后端源码和前端构建产物。

复制环境变量示例并修改为实际域名：

```bash
cp .env.example .env
```

```dotenv
DATA_SOURCE_CONFIG_UI_URI=https://your-domain.example/dataSyncConfig
APP_PORT=8081
```

拉取镜像并启动：

```bash
docker compose pull
docker compose up -d
```

查看容器状态与日志：

```bash
docker compose ps
docker compose logs -f app
```

`APP_PORT` 会同时控制后端监听端口和宿主机端口映射。服务只绑定宿主机环回地址，例如默认配置为 `127.0.0.1:8081`，建议通过 Caddy 对外提供 HTTPS 服务。修改端口后，也需要同步修改 Caddy 的 `reverse_proxy` 地址。

更新部署：

```bash
git pull
docker compose pull
docker compose up -d
```

停止服务：

```bash
docker compose down
```

如需在本机手动构建镜像：

```bash
docker build -t feishu-base-data-sync-demo:local .
```

## 开发说明

- `dist/`、`node_modules/`、`.venv/` 和缓存文件均已加入 `.gitignore`。
- `uv.lock` 与 `pnpm-lock.yaml` 应提交，以保证依赖版本可复现。
- 当前接口使用内存中的测试数据，不包含数据库或持久化存储。
- 请求签名暂未实现，仅适合测试和协议联调。
