# CodeJudge 在线代码评测平台

CodeJudge 是一个基于 FastAPI 的后端实习项目，模拟在线刷题平台的核心功能：用户认证、题目管理、代码提交、自动评测、提交限流、提交记录、排行榜和 Docker 化部署。

## 技术栈

- FastAPI + Pydantic: REST API 与参数校验
- SQLAlchemy + Alembic: ORM 与数据库迁移
- SQLite / PostgreSQL: 数据持久化
- Redis: 提交限流与 Celery Broker
- Celery: 可选异步评测任务
- JWT: 登录认证与接口权限控制
- Docker Compose: API、Worker、PostgreSQL、Redis 编排
- Pytest: 基础接口测试

## 已实现功能

普通用户：

- 注册、登录、退出
- 查看题目列表和题目详情
- 编写并提交 Python 代码
- 查看评测状态和错误信息
- 查看个人提交记录
- 查看排行榜

管理员：

- 创建题目
- 编辑题目
- 删除没有提交记录的题目
- 管理题目描述、难度、标签、时间限制和测试用例

后端能力：

- 使用 JWT 保护用户接口和管理员接口
- 使用 SQLAlchemy 设计用户、题目、测试用例、提交记录等数据模型
- 使用本地子进程执行代码评测，并通过超时控制处理 Time Limit Exceeded
- 支持 Accepted、Wrong Answer、Runtime Error、Time Limit Exceeded 等评测结果
- 支持 Redis 滑动窗口限流；Redis 未启动时本地演示会自动放行
- 支持 Celery 异步评测；本地默认使用同步评测，便于单服务演示

## 本地运行

在 PyCharm 中打开：

```text
D:\CodeJudge
```

推荐解释器：

```text
D:\Anaconda3\envs\abc\python.exe
```

运行：

```bash
python -m uvicorn app.main:app --reload
```

如果 8000 端口被旧进程占用，可以换端口：

```bash
python -m uvicorn app.main:app --port 8001
```

访问页面：

```text
http://127.0.0.1:8000/
```

接口文档：

```text
http://127.0.0.1:8000/docs
```

管理员账号：

```text
admin
admin123
```

## Celery 异步评测

本地默认 `.env` 中：

```text
USE_CELERY=false
```

这样只启动 FastAPI 就能完整演示。需要展示 Celery 时，改成：

```text
USE_CELERY=true
```

然后启动 Redis 和 Worker：

```bash
celery -A app.services.tasks.celery_app worker --loglevel=info --pool=solo
```

## Docker 运行

将 `.env.example` 复制为 `.env`，并把数据库地址改成：

```text
postgresql+psycopg2://codejudge:codejudge@db:5432/codejudge
```

启动：

```bash
docker compose up --build
```

## 核心接口

- `POST /auth/register`: 注册用户
- `POST /auth/login`: 登录并获取 JWT
- `GET /auth/me`: 获取当前用户
- `GET /problems`: 题目列表
- `GET /problems/{problem_id}`: 题目详情
- `POST /problems`: 管理员创建题目
- `PUT /problems/{problem_id}`: 管理员编辑题目
- `DELETE /problems/{problem_id}`: 管理员删除题目
- `POST /submissions`: 提交代码
- `GET /submissions`: 我的提交记录
- `GET /submissions/{submission_id}`: 查询评测结果
- `GET /leaderboard`: 排行榜

## 简历写法

CodeJudge 在线代码评测平台 | FastAPI、SQLAlchemy、SQLite/PostgreSQL、Redis、Celery、Docker

- 基于 FastAPI 开发在线代码评测平台，支持用户注册登录、题目管理、代码提交、自动评测、提交记录和排行榜。
- 使用 SQLAlchemy 设计用户、题目、测试用例、提交记录等核心数据表，并通过 JWT 实现普通用户与管理员权限控制。
- 实现代码评测状态流转，支持 Accepted、Wrong Answer、Runtime Error、Time Limit Exceeded 等结果。
- 使用 Redis 实现用户提交限流，并预留 Celery 异步评测能力，降低提交接口与评测逻辑耦合。
- 提供完整前端演示页面和 Swagger API 文档，支持普通用户刷题流程与管理员题目 CRUD。
- 使用 Docker Compose 编排 FastAPI、PostgreSQL、Redis、Celery Worker，支持项目一键部署。
