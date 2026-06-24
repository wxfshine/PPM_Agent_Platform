# PPM Agent Platform

通用可配置项目流程管理平台 - 支持多系统数据采集、规则引擎、状态机、SLA监控、风险预警、审批流转

## 功能特性

- **多系统数据采集**: 支持SharePoint、TFS、Outlook、TestLink、FTP、Hawkeye等系统数据采集
- **规则引擎**: 支持正则匹配、OCR解析、数据结构化绑定
- **节点状态机**: 灵活的流程节点状态转换管理
- **SLA监控**: 自动监控节点SLA状态
- **风险预警**: 自动识别和预警项目风险
- **审批流转**: 可配置的审批流程
- **TFS双向同步**: 与TFS系统的双向数据同步
- **泳道图管理**: 可视化泳道图模板和实例管理
- **迭代周期**: 支持周/月/年及自定义迭代周期
- **AI智能体**: 预留AI智能体抽象服务接口

## 技术栈

- Python 3.10+
- FastAPI
- SQLAlchemy 2.0 (异步)
- MySQL 8.0
- APScheduler
- Pydantic

## 项目结构

```
PPM_Agent_Platform/
├── app/
│   ├── common/              # 公共工具
│   ├── config.py            # 配置管理
│   ├── core_business/      # 核心业务层
│   │   ├── services/        # 业务服务
│   │   └── ai_agent_base/   # AI智能体服务
│   ├── data_acquisition/    # 数据采集层
│   │   └── system_collectors/  # 系统采集器
│   ├── data_processing/     # 数据处理层
│   │   └── rule_engine/     # 规则引擎
│   ├── persistence/         # 数据持久化层
│   │   ├── models/          # ORM模型
│   │   └── repositories/    # 数据仓储
│   ├── presentation/        # 展示交互层
│   │   ├── api/v1/         # API路由
│   │   └── schemas/         # Pydantic模型
│   └── security/            # 安全支撑层
├── docs/                    # 文档
├── scripts/                 # 脚本
├── tests/                   # 测试
├── main.py                  # 应用入口
└── requirements.txt         # 依赖
```

## 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 配置环境变量

复制 `.env.example` 为 `.env` 并配置：

```bash
cp .env.example .env
```

### 3. 初始化数据库

```bash
python scripts/init_db.py
```

### 4. 初始化泳道图模板

```bash
python scripts/init_swimlane_templates.py
```

### 5. 启动应用

```bash
python main.py
```

或使用 uvicorn：

```bash
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

### 6. 访问API文档

- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## API接口

### 用户管理
- `POST /api/v1/users/login` - 用户登录
- `POST /api/v1/users/register` - 用户注册
- `GET /api/v1/users` - 用户列表
- `GET /api/v1/users/me` - 当前用户信息

### 项目管理
- `POST /api/v1/projects` - 创建项目
- `GET /api/v1/projects` - 项目列表
- `GET /api/v1/projects/{id}` - 项目详情
- `POST /api/v1/projects/{id}/pm` - 分配项目经理
- `POST /api/v1/projects/{id}/members` - 添加成员

### 迭代管理
- `POST /api/v1/iterations` - 创建迭代
- `POST /api/v1/iterations/natural-month` - 创建自然月度迭代
- `GET /api/v1/iterations/{id}` - 迭代详情
- `GET /api/v1/iterations/{id}/progress` - 迭代进度
- `POST /api/v1/iterations/{id}/start` - 开始迭代
- `POST /api/v1/iterations/{id}/complete` - 完成迭代

### 任务管理
- `POST /api/v1/tasks` - 创建任务
- `GET /api/v1/tasks/{id}` - 任务详情
- `POST /api/v1/tasks/{id}/start` - 开始任务
- `POST /api/v1/tasks/{id}/complete` - 完成任务
- `GET /api/v1/tasks/my/tasks` - 我的任务

### 看板
- `GET /api/v1/board/iteration/{id}` - 迭代看板
- `GET /api/v1/board/instances` - 节点实例列表
- `POST /api/v1/board/instances/{id}/start` - 开始实例
- `POST /api/v1/board/instances/{id}/complete` - 完成实例
- `POST /api/v1/board/instances/{id}/block` - 阻塞实例
- `POST /api/v1/board/instances/{id}/unblock` - 解除阻塞

### 泳道图
- `GET /api/v1/swimlane/templates` - 模板列表
- `GET /api/v1/swimlane/templates/{id}` - 模板详情
- `POST /api/v1/swimlane/templates` - 创建模板
- `GET /api/v1/swimlane/instances` - 实例列表
- `PATCH /api/v1/swimlane/instances/{id}` - 更新实例

## 配置说明

### 数据库配置

```env
DB_HOST=localhost
DB_PORT=3306
DB_NAME=ppm_platform
DB_USER=root
DB_PASSWORD=your_password
```

### 应用配置

```env
APP_HOST=0.0.0.0
APP_PORT=8000
APP_DEBUG=false
```

### JWT配置

```env
SECRET_KEY=your_secret_key
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
```

## 泳道图状态

| 状态 | 颜色 | 说明 |
|------|------|------|
| planned | 灰色 | 计划中 |
| active | 蓝色 | 进行中 |
| completed | 绿色 | 已完成 |
| blocked | 红色 | 已阻塞 |
| error | 橙色 | 异常 |

## 定时任务

| 任务 | 类型 | 默认间隔 |
|------|------|----------|
| SLA监控 | SLA_MONITOR | 30分钟 |
| 风险检查 | RISK_CHECK | 1小时 |
| TFS同步 | TFS_SYNC | 15分钟 |
| 迭代自动创建 | ITERATION_AUTO_CREATE | 每月1号 |

## 测试

```bash
# 运行所有测试
pytest

# 运行指定测试
pytest tests/test_swimlane.py

# 生成覆盖率报告
pytest --cov=app tests/
```

## Docker部署

### 构建镜像

```bash
docker build -t ppm-agent-platform .
```

### 使用Docker Compose

```bash
docker-compose up -d
```

## 文档

- [架构文档](docs/architecture.md)
- [数据库文档](docs/database_schema.md)

## 许可证

MIT License

## 联系方式

- Issue: https://github.com/your-repo/issues
