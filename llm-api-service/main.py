"""
阶段 1 骨架：FastAPI + LLM 调用服务
====================================
学习要点（对照学习计划 v1.0 阶段 1）：
1. FastAPI 接口定义与请求体校验（Pydantic）
2. OpenAI 兼容协议接入（DeepSeek / 豆包 / OpenAI 改 base_url 即可）
3. 非流式 / 流式(SSE) 两种返回方式
4. 超时、重试、降级兜底的工程处理
5. 密钥与配置走环境变量，不落代码、不进交付包

启动见同目录 README.md。
"""

import asyncio
import logging
import os
from typing import Dict, List, Optional

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.responses import StreamingResponse
from openai import (
    APIConnectionError,
    APIStatusError,
    APITimeoutError,
    AsyncOpenAI,
)
from pydantic import BaseModel, Field

# 读取 .env（本地开发用；生产由环境变量注入）
load_dotenv()

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("llm-api")

BASE_URL = os.getenv("LLM_BASE_URL", "https://api.deepseek.com/v1")
API_KEY = os.getenv("LLM_API_KEY", "")
MODEL = os.getenv("LLM_MODEL", "deepseek-chat")
MAX_RETRY = int(os.getenv("LLM_MAX_RETRY", "2"))
TIMEOUT = float(os.getenv("LLM_TIMEOUT", "30"))

app = FastAPI(title="week1-llm-api", version="1.0")

# OpenAI 兼容客户端：懒加载，避免未配置密钥时模块导入即报错。
# timeout 同时约束连接与读取；首次实际调用时才构造客户端。
_client: Optional[AsyncOpenAI] = None


def get_client() -> AsyncOpenAI:
    global _client
    if _client is None:
        _client = AsyncOpenAI(base_url=BASE_URL, api_key=API_KEY, timeout=TIMEOUT)
    return _client


# ---------- 请求/响应模型 ----------

class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=4000, description="用户问题")
    system: Optional[str] = Field(None, description="系统提示词，可选")
    temperature: float = Field(0.0, ge=0.0, le=2.0, description="采样温度，0 偏稳定")


def build_messages(req: ChatRequest) -> List[Dict[str, str]]:
    """把请求组装成 LLM 消息列表：system 在前，user 在后。"""
    messages: List[Dict[str, str]] = []
    if req.system:
        messages.append({"role": "system", "content": req.system})
    messages.append({"role": "user", "content": req.message})
    return messages


# ---------- LLM 调用封装（含重试） ----------

async def call_complete(messages: List[Dict[str, str]], temperature: float) -> str:
    """非流式调用，带有限次重试；重试耗尽后抛出最后一个异常。"""
    last_err: Optional[Exception] = None
    for attempt in range(MAX_RETRY + 1):
        try:
            resp = await get_client().chat.completions.create(
                model=MODEL,
                messages=messages,
                temperature=temperature,
                stream=False,
            )
            return resp.choices[0].message.content or ""
        except (APITimeoutError, APIConnectionError, APIStatusError) as e:
            last_err = e
            logger.warning("LLM 调用失败 attempt=%d err=%s", attempt, e)
            if attempt < MAX_RETRY:
                # 简单退避：1.5s、3.0s……
                await asyncio.sleep(1.5 * (attempt + 1))
    assert last_err is not None
    raise last_err


# ---------- 接口 ----------

@app.get("/health")
async def health() -> Dict[str, str]:
    """健康检查：不调用模型，只返回服务与配置状态。"""
    return {"status": "ok", "model": MODEL, "base_url": BASE_URL}


@app.post("/api/chat")
async def chat(req: ChatRequest) -> Dict[str, object]:
    """非流式对话：一次性返回完整回复；失败走降级兜底。"""
    if not API_KEY or API_KEY.startswith("sk-在此"):
        raise HTTPException(status_code=500, detail="未配置 LLM_API_KEY（请在 .env 填写）")

    try:
        content = await call_complete(build_messages(req), req.temperature)
        return {"reply": content, "model": MODEL, "fallback": False}
    except Exception:
        # 降级：不把异常栈抛给前端，返回可控提示并记录日志
        logger.exception("非流式调用最终失败")
        return {
            "reply": "服务暂时不可用，请稍后再试（已记录日志）。",
            "model": MODEL,
            "fallback": True,
        }


@app.post("/api/chat/stream")
async def chat_stream(req: ChatRequest) -> StreamingResponse:
    """流式对话：SSE 逐块返回文本，结束标记 [DONE]。"""
    if not API_KEY or API_KEY.startswith("sk-在此"):
        raise HTTPException(status_code=500, detail="未配置 LLM_API_KEY（请在 .env 填写）")

    messages = build_messages(req)

    async def event_gen():
        try:
            stream = await get_client().chat.completions.create(
                model=MODEL,
                messages=messages,
                temperature=req.temperature,
                stream=True,
            )
            async for chunk in stream:
                delta = chunk.choices[0].delta.content
                if delta:
                    yield f"data: {delta}\n\n"
            yield "data: [DONE]\n\n"
        except Exception:
            logger.exception("流式调用失败")
            yield "data: 服务暂时不可用，请稍后再试。\n\n"

    return StreamingResponse(
        event_gen(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )
