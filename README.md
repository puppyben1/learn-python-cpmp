# 知光平台 (Zhiwen)

知识获取与分享社区 — 支持发布知识文章、点赞收藏、关注取关、Feed 流、AI 摘要生成与 RAG 智能问答。

## 项目结构

```
zhiwen/
├── backend/     # Java Spring Boot 后端
├── frontend/    # React + Vite 前端
└── README.md
```

## 技术栈

| 层级 | 技术 |
|------|------|
| 后端框架 | Java 21, Spring Boot, Spring Security, Spring AI |
| 数据库 | MySQL, Redis, Elasticsearch |
| 消息队列 | Kafka + Canal (Outbox 模式) |
| 对象存储 | 阿里云 OSS |
| 缓存 | Caffeine (L1) + Redis (L2) |
| AI | DeepSeek + OpenAI Embedding + RAG |
| 前端 | React + TypeScript + Vite |

## 项目亮点

- **JWT 双令牌认证** — RS256 签名，15min Access Token + 7d Refresh Token，Redis 白名单即时撤销
- **Redis 定制化计数系统** — SDS 二进制紧凑存储 + Lua 原子更新 + 采样一致性校验
- **渐进式发布** — OSS 预签名直传，DeepSeek AI 一键摘要
- **Outbox + Canal + Kafka 事件驱动** — 关注/计数异步解耦，保证最终一致
- **分片位图幂等设计** — 点赞判重 + Kafka 灾难回放
- **Feed 三级缓存** — Caffeine + Redis 页面/片段缓存 + HotKey 动态探测定长 + Single-Flight 防回源风暴
- **Elasticsearch 搜索** — BM25 + function_score 业务权重融合 + completion suggester
- **RAG 知识问答** — 向量检索 + Prompt 构造 + LLM 流式生成

## 快速开始

### 环境依赖

- Java 21
- Maven 3.9+
- Node.js 18+
- MySQL 8.0
- Redis 7.x
- Kafka 3.x
- Elasticsearch 8.x
- Canal 1.1.x (可选，关系系统需要)

### 后端配置

1. 复制并修改配置文件：

```bash
cd backend
cp src/main/resources/application-local.yml.example src/main/resources/application-local.yml
```

2. 配置以下环境变量或直接修改 `application.yml`：

| 配置项 | 环境变量 | 说明 |
|--------|----------|------|
| MySQL | `DB_USERNAME`, `DB_PASSWORD` | 数据库连接 |
| Redis | `REDIS_HOST`, `REDIS_PORT` | 默认 localhost:6379 |
| Kafka | `KAFKA_BOOTSTRAP_SERVERS` | 默认 localhost:9092 |
| Elasticsearch | `ES_URIS` | 默认 localhost:9201 |
| DeepSeek API Key | `DEEPSEEK_API_KEY` | [申请地址](https://platform.deepseek.com) |
| OpenAI API Key | `OPENAI_API_KEY` | [阿里百炼](https://bailian.console.aliyun.com) |
| OSS AccessKey | `OSS_ACCESS_KEY_ID`, `OSS_ACCESS_KEY_SECRET` | 阿里云 OSS |
| Canal 密码 | `CANAL_PASSWORD` | Canal 连接密码 |
| JWT 密钥 | `JWT_PRIVATE_KEY_PATH`, `JWT_PUBLIC_KEY_PATH` | RSA 密钥对路径 |

3. 生成 JWT 密钥对：

```bash
openssl genrsa -out src/main/resources/keys/private.pem 2048
openssl rsa -in src/main/resources/keys/private.pem -pubout -out src/main/resources/keys/public.pem
```

4. 初始化数据库：

```bash
mysql -u root -p < db/schema.sql
```

5. 启动后端：

```bash
mvn spring-boot:run
```

### 前端配置

```bash
cd frontend
npm install
npm run dev
```

前端开发服务器默认运行在 `http://localhost:5173`。

### 后端 API 端口

后端默认运行在 `http://localhost:8080`。

## API 文档

详见 `backend/docs/` 和 `frontend/docs/` 目录下的接口文档。

## 页面展示

![首页](https://free.picui.cn/free/2026/03/29/69c8db2c32d74.png)
![知文详情](https://free.picui.cn/free/2026/03/29/69c8db2ead009.png)
![创建页面](https://free.picui.cn/free/2026/03/29/69c8db2b93e32.png)
![个人主页](https://free.picui.cn/free/2026/03/29/69c8db2b89818.png)
![搜索](https://free.picui.cn/free/2026/03/29/69c8db2bd181e.png)
![AI 问答](https://free.picui.cn/free/2026/03/29/69c8db2c30a4b.png)
