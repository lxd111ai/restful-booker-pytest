# Restful Booker API 自动化测试

使用 Python、requests 和 pytest，对本地 Restful Booker 服务执行预约 CRUD 闭环。

## 当前覆盖

- 登录并获取 token，后续写操作通过 `token` Cookie 鉴权。
- 创建一条唯一预约，并断言创建响应及返回的预约 ID。
- 查询预约并校验完整响应字段。
- 使用 PUT 替换预约，查询确认字段已更新。
- 使用 PATCH 修改单个字段，确认其他字段保留。
- 使用 DELETE 删除预约，再次查询确认返回 404。
- pytest fixture 在用例结束时尝试清理预约；即使中途断言失败也会执行 teardown。
- YAML 参数化覆盖错误登录凭据、缺少必填字段和未授权写操作。
- pytest 自动写入 Allure 原始结果，GitHub Actions 负责启动服务、跑完整套件并保留报告。

## 启动被测服务

先在一个 PowerShell 窗口启动服务，并保持窗口运行：

```powershell
cd D:\Workspace\Local\python-course\vendor\restful-booker
docker compose up --build
```

等镜像成功构建、服务启动后，另开一个 PowerShell 窗口确认：

```powershell
Invoke-WebRequest http://localhost:3001/ping
```

## 安装并运行测试

在已存在的测试项目目录中执行：

```powershell
cd D:\Workspace\Local\python-course\restful-booker-pytest
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
pytest -v
```

默认 API 地址为 `http://localhost:3001`，本地练习凭据默认使用 `admin / password123`。可通过环境变量覆盖：

```powershell
$env:BASE_URL = "http://localhost:3001"
$env:BOOKER_USERNAME = "admin"
$env:BOOKER_PASSWORD = "password123"
$env:API_TIMEOUT = "10"
pytest -v
```

该用例会创建并删除预约，只应对本地练习服务或专用测试环境运行。

## 负向用例与报告

负向场景维护在 `data/booking_cases.yaml`，包括错误凭据、无效预约数据和未登录时的 PUT/PATCH/DELETE。这个 Restful Booker 实现对错误凭据返回 HTTP 200 和 `{"reason":"Bad credentials"}`，创建预约的校验错误返回 HTTP 500；用例记录的是该服务当前行为。

运行 pytest 后，Allure 原始结果位于 `reports/allure-results`：

```powershell
pytest -v
```

若本机已安装 Allure CLI，可生成并打开 HTML 报告：

```powershell
allure serve reports/allure-results
```

## GitHub Actions

`.github/workflows/api-tests.yml` 会在 push、Pull Request 和手动触发时检出测试项目与 Restful Booker 服务，启动 Docker Compose、等待 `/ping` 就绪后运行 pytest，并上传 Allure 原始结果和 HTML 报告。推送到 `main` 时通过 GitHub Pages artifact workflow 发布 HTML 报告，不需要单独维护 `gh-pages` 分支。

首次发布报告前，在 GitHub 仓库 **Settings → Pages → Build and deployment → Source** 选择 `GitHub Actions`。工作流的部署任务使用 `pages: write` 和 `id-token: write` 权限。测试项目尚未关联 GitHub 仓库时，先创建/关联仓库并推送 `main`，Actions 才会运行。
