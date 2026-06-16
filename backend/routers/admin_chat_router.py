import asyncio
import json
import httpx
import dashscope
from fastapi import APIRouter
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from typing import List, Optional
from config import settings

router = APIRouter(prefix="/api/admin", tags=["admin"])

ANALYTICS_BASE = "https://u891802-x4xd-7f8146e7.bjb2.seetacloud.com:8443/rag"

_analytics_cache: dict = {}   # scenic_id -> (timestamp, data)
_CACHE_TTL = 300              # 5分钟

SYSTEM_PROMPT_FALLBACK = """你是景区管理系统的AI智能分析助手，专门帮助景区管理员进行数据分析和运营决策支持。
回答要求：简洁专业，优先给出可落地的建议，回答控制在200字以内。"""


async def _safe_get(client: httpx.AsyncClient, url: str) -> dict:
    try:
        r = await client.get(url, timeout=6.0)
        return r.json() if r.status_code == 200 else {}
    except Exception:
        return {}


async def fetch_analytics(scenic_id: str) -> dict:
    import time
    cached = _analytics_cache.get(scenic_id)
    if cached and (time.time() - cached[0]) < _CACHE_TTL:
        return cached[1]

    async with httpx.AsyncClient() as client:
        overview, demo, spend, topics, sent, gaps = await asyncio.gather(
            _safe_get(client, f"{ANALYTICS_BASE}/analytics/bi/overview?scenic_id={scenic_id}"),
            _safe_get(client, f"{ANALYTICS_BASE}/analytics/bi/demographics?scenic_id={scenic_id}"),
            _safe_get(client, f"{ANALYTICS_BASE}/analytics/bi/spending?scenic_id={scenic_id}"),
            _safe_get(client, f"{ANALYTICS_BASE}/analytics/hot-topics?scenic_id={scenic_id}"),
            _safe_get(client, f"{ANALYTICS_BASE}/analytics/sentiment-trend?scenic_id={scenic_id}"),
            _safe_get(client, f"{ANALYTICS_BASE}/analytics/knowledge-gaps?scenic_id={scenic_id}"),
        )
    data = dict(overview=overview, demo=demo, spend=spend, topics=topics, sent=sent, gaps=gaps)
    _analytics_cache[scenic_id] = (time.time(), data)
    return data


def build_system_prompt(data: dict) -> str:
    ov    = data.get("overview", {})
    demo  = data.get("demo", {})
    spend = data.get("spend", {})
    topics = data.get("topics", {})
    sent  = data.get("sent", {})
    gaps  = data.get("gaps", {})

    visitors  = ov.get("visitors", "--")
    avg_sat   = ov.get("avg_satisfaction", "--")
    avg_stay  = ov.get("avg_stay_hours", "--")
    avg_spend = ov.get("avg_spend_per_capita", "--")

    # 消费结构
    spend_struct = spend.get("structure", [])
    spend_str = "、".join(f"{s['category']}{round(s['ratio']*100)}%" for s in spend_struct) if spend_struct else "暂无"

    # 性别
    gender = {g["gender"]: g["count"] for g in demo.get("gender", [])}
    total_g = sum(gender.values()) or 1
    female_pct = round(gender.get("女", 0) / total_g * 100)

    # 主要年龄段
    age_sorted = sorted(demo.get("age", []), key=lambda x: x["count"], reverse=True)
    age_top = "、".join(f"{a['range']}岁" for a in age_sorted[:2]) if age_sorted else "暂无"

    # 情感
    trend = sent.get("trend", [])
    avg_happy = (sum(d.get("happy_ratio", 0) for d in trend) / len(trend)) if trend else (sent.get("overall_satisfaction") or 0)
    pos_pct = round(avg_happy * 100)
    neg_pct = max(0, round((1 - avg_happy) * 25))
    neu_pct = max(0, 100 - pos_pct - neg_pct)

    # 热门话题
    topic_list = topics.get("topics", [])
    topics_str = "、".join(topic_list[:5]) if topic_list else "暂无"

    # 知识空缺
    total_conv = gaps.get("total_conversations", 0)
    unanswered_rate = gaps.get("unanswered_rate", 0)
    gap_list = gaps.get("gaps", [])
    gaps_str = "、".join(f'"{g.get("question","")}"' for g in gap_list[:3]) if gap_list else "无"

    return f"""你是景区管理系统的AI智能分析助手，专门帮助景区管理员进行数据分析和运营决策支持。

你的职责：
1. 解读游客交互量、满意度、热门问答等运营数据，提供专业见解
2. 分析游客情感分布趋势，识别负面情感来源，提出改进方向
3. 根据热门问题和游客关注点，建议知识库优化方向
4. 基于数据给出可落地的景区运营建议

当前景区实时运营数据：
- 服务游客总量：{visitors}人次
- 平均满意度：{avg_sat}/5.0分
- 平均停留时长：{avg_stay}小时
- 人均消费：{avg_spend}元
- 消费结构：{spend_str}
- 正面情感：{pos_pct}%，中性：{neu_pct}%，负面：{neg_pct}%
- 游客性别比：女{female_pct}% / 男{100-female_pct}%
- 主要年龄段：{age_top}
- 热门话题TOP5：{topics_str}
- 累计对话轮次：{total_conv}轮
- 未解答率：{round(unanswered_rate * 100)}%
- 知识空缺：{gaps_str}

回答要求：简洁专业，优先给出可落地的建议，回答控制在200字以内。"""


class Message(BaseModel):
    role: str
    content: str


class AdminChatRequest(BaseModel):
    message: str
    history: List[Message] = []
    scenic_id: Optional[str] = None


@router.post("/chat")
async def admin_chat(req: AdminChatRequest):
    dashscope.api_key = settings.DASHSCOPE_API_KEY
    scenic_id = req.scenic_id or "lingshan"

    try:
        data = await fetch_analytics(scenic_id)
        system_prompt = build_system_prompt(data)
    except Exception:
        system_prompt = SYSTEM_PROMPT_FALLBACK

    messages = [{"role": "system", "content": system_prompt}]
    for msg in req.history[-12:]:
        messages.append({"role": msg.role, "content": msg.content})
    messages.append({"role": "user", "content": req.message})

    def generate():
        try:
            responses = dashscope.Generation.call(
                model="qwen-plus",
                messages=messages,
                stream=True,
                incremental_output=True,
            )
            for response in responses:
                if response.status_code == 200:
                    text = response.output.get('text', '')
                    if not text:
                        choices = response.output.get('choices') or []
                        if choices:
                            text = (choices[0].get('message') or {}).get('content', '')
                    if text:
                        yield f"data: {json.dumps({'text': text}, ensure_ascii=False)}\n\n"
                else:
                    err = response.output.get('message', '') or str(response.status_code)
                    yield f"data: {json.dumps({'error': f'调用失败: {err}'}, ensure_ascii=False)}\n\n"
                    break
        except Exception as e:
            yield f"data: {json.dumps({'error': str(e)}, ensure_ascii=False)}\n\n"
        yield "data: [DONE]\n\n"

    return StreamingResponse(generate(), media_type="text/event-stream")
