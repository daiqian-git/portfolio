# portfolio-repo

个人后端 / 自动化工具方向的公开代码示例仓库，用于展示 API 服务封装、工程化处理与脚本工具链的代码质量与风格。所有示例均可在本地离线启动，密钥与配置通过环境变量注入，不写入代码。

## 目录结构

```
portfolio-repo/
├─ README.md
├─ .gitignore
├─ llm-api-service/            # FastAPI + LLM 调用服务骨架
│  ├─ main.py                  # 健康检查 / 非流式对话 / 流式(SSE) 接口
│  ├─ requirements.txt         # 依赖清单
│  ├─ .env.example             # 配置模板（密钥走环境变量，不提交 .env）
│  └─ README.md                # 模块说明与启动、测试方式
└─ delivery-validator-demo/     # 交付包离线静态校验工具示例
   ├─ validate.py              # 编码硬门 / 文件白名单 / 配置一致性断言
   ├─ make_samples.py          # 生成演示样例（合规 / 含拦截项）
   ├─ run_demo.py              # 跑样例并生成终端风格 HTML 报告
   └─ README.md                # 模块说明与运行方式
```

## 模块说明

### llm-api-service

基于 FastAPI 的 LLM 调用服务骨架，覆盖以下工程点：

- 请求体校验（字段长度、采样温度范围，Pydantic）；
- OpenAI 兼容协议接入（DeepSeek / 豆包 / OpenAI，改 `base_url` 与模型名即可切换）；
- 非流式 / 流式(SSE) 两种返回；
- 调用超时控制、有限次重试与简单退避；
- 调用失败的降级兜底（不把异常栈抛给前端，记录日志）；
- 密钥与配置走环境变量，不落代码、不进交付包。

本地启动与测试方式见 `llm-api-service/README.md`。

### delivery-validator-demo

私有化交付配套的出包硬门校验工具示例，离线静态断言：

- 编码硬门：`.ps1` UTF-8 BOM、`.bat` CRLF 换行；
- 文件白名单清单：必需文件缺失即拦截；
- 配置模板一致性：实际配置键覆盖模板必填键。

运行方式见 `delivery-validator-demo/README.md`。

## 技术栈

Python 3.11 · FastAPI · Uvicorn · OpenAI 兼容 SDK · Pydantic · python-dotenv · 静态校验脚本（标准库）

## 本地开发

```powershell
# 进入模块目录
cd llm-api-service

# 建议虚拟环境
py -3.11 -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt

# 复制配置模板并填写密钥
Copy-Item .env.example .env

# 启动（默认 8011 端口）
python -m uvicorn main:app --reload --port 8011
```

健康检查不调用模型：`GET http://127.0.0.1:8011/health`。

## 安全与脱敏说明

- 仓库不含任何真实密钥、客户信息、内网地址或部署凭证；
- 密钥、接口地址等敏感配置均通过环境变量 / `.env` 注入，`.env` 已在 `.gitignore` 中排除；
- 示例数据仅用于本地演示，不对应任何真实业务数据。
