# week1-llm-api · FastAPI + LLM 调用骨架

> 对应《AI Agent工程师学习计划v1.0.md》阶段 1。
> 目标：用 Python 起一个可对外提供接口的 LLM 调用服务，跑通非流式、流式、超时重试与降级兜底。

## 目录内容

| 文件 | 说明 |
|---|---|
| `main.py` | FastAPI 服务：健康检查、非流式 `/api/chat`、流式 `/api/chat/stream`(SSE) |
| `requirements.txt` | 依赖清单 |
| `.env.example` | 配置模板，复制为 `.env` 后填密钥（`.env` 不提交、不进交付包） |

## 一、环境准备（Windows PowerShell）

```powershell
# 进入本目录
cd llm-api-service

# 用 Python 3.11 建虚拟环境
py -3.11 -m venv .venv

# 激活
.venv\Scripts\Activate.ps1

# 装依赖
pip install -r requirements.txt
```

## 二、配置密钥

```powershell
Copy-Item .env.example .env
# 编辑 .env，填入 LLM_API_KEY；默认接 DeepSeek，换豆包/OpenAI 改 LLM_BASE_URL 与 LLM_MODEL
```

> 兼容 OpenAI 协议：DeepSeek、豆包、OpenAI 的调用结构一致，只改 `base_url` 和模型名。

## 三、启动服务

```powershell
uvicorn main:app --reload --port 8011
```

启动后接口文档（Swagger）：<http://127.0.0.1:8011/docs>

## 四、接口与测试

### 1. 健康检查（不调用模型）

```powershell
Invoke-RestMethod http://127.0.0.1:8011/health
```

### 2. 非流式对话 `POST /api/chat`

请求体：

```json
{
  "message": "用一句话说明什么是 RAG",
  "system": "你是技术讲解助手，回答简洁准确。",
  "temperature": 0.0
}
```

PowerShell 调用（注意 UTF-8 编码，避免中文乱码）：

```powershell
$body = @{ message = "用一句话说明什么是 RAG"; system = "你是技术讲解助手，回答简洁准确。" } | ConvertTo-Json
$bytes = [Text.Encoding]::UTF8.GetBytes($body)
Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8011/api/chat -ContentType "application/json; charset=utf-8" -Body $bytes
```

### 3. 流式对话 `POST /api/chat/stream`

返回 `text/event-stream`，逐块 `data: ` 推送文本，结束标记 `data: [DONE]`。
可在 Swagger 页面直接试，或用 `curl -N http://127.0.0.1:8011/api/chat/stream`（带 POST body）观察分块输出。

## 五、本骨架已经覆盖的工程点

- 请求体校验（字段长度、温度范围）；
- 模型调用超时控制；
- 有限次重试 + 简单退避；
- 调用失败的降级兜底（不把异常栈抛给前端，记录日志）；
- 密钥与配置走环境变量；
- 非流式 / 流式两种返回。

## 六、扩展练习（按顺序做，对应后续阶段）

1. **会话历史**：请求支持传入历史消息，服务端按 sessionId 暂存多轮上下文。
2. **工具调用占位**：定义工具 schema（名称/入参/说明），让模型选择是否调用，为阶段 3 的 Function Calling / MCP 打基础。
3. **链路追踪**：给每次请求生成 trace id，日志带上 trace id、模型名、耗时、是否降级。
4. **配置化参数**：把 `max_tokens`、`temperature` 等做成请求可覆盖项。
5. **小评测脚本**：固定一组问题集，批量调用并记录回复、耗时、是否命中预期，沉淀评估习惯（阶段 2 复用）。

## 七、注意事项

- `.env` 含密钥，不要提交到仓库、不要打进交付包。
- 本地调试用 DeepSeek/豆包免费额度即可，注意 `temperature=0` 便于复现结果。
- 若 `uvicorn` 命令找不到，确认虚拟环境已激活，或用 `python -m uvicorn main:app --reload --port 8011`。
