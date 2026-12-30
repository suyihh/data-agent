# ===== 最小可跑示例：同一个图，换 6 种 stream_mode 看输出差异 =====
import asyncio
from typing import TypedDict
from langgraph.graph import StateGraph, START, END
from langgraph.config import get_stream_writer
from langchain.chat_models import init_chat_model

from app.conf.app_config import app_config


class S(TypedDict, total=False):
    n: int
    msg: str
    answer: str

llm = init_chat_model(model=app_config.llm.model_name,
                      model_provider="openai",
                      api_key=app_config.llm.api_key,
                      base_url=app_config.llm.base_url,
                      temperature=0)


def node_a(state: S):
    w = get_stream_writer()                    # 等价于 runtime.stream_writer
    w({"step": "a", "status": "running"})
    return {"n": state.get("n", 0) + 1}


def node_b(state: S):
    w = get_stream_writer()
    w({"step": "b", "status": "running"})
    return {"msg": f"done n={state['n']}"}


async def node_c(state: S):
    resp = await llm.ainvoke("用一句话解释什么是 SQL")
    return {"answer": resp.content}


g = StateGraph(S)
g.add_node("a", node_a)
g.add_node("b", node_b)
g.add_node("c", node_c)
g.add_edge(START, "a")
g.add_edge("a", "b")
g.add_edge("b", "c")
g.add_edge("c", END)
graph = g.compile()


async def show(mode):
    print("\n" + "=" * 30, mode)
    async for chunk in graph.astream({"n": 0}, stream_mode=mode):
        print(chunk)


async def show_multi():
    print("\n" + "=" * 30, '["updates", "custom"]')
    async for mode, chunk in graph.astream({"n": 0}, stream_mode=["updates", "custom"]):
        print(mode, "->", chunk)


async def main():
    await show("values")     # 每个节点后吐【完整状态】{'n':1,'msg':'done n=1','answer':...}
    await show("updates")    # 每个节点后只吐【本次改动】{'a': {'n': 1}}
    await show("custom")     # 只吐 writer(...) 写的内容
    await show("messages")   # 吐 (token片段, metadata) 元组，LLM 逐字输出
    await show("debug")      # 吐带 type 的多种事件（checkpoint/task/节点开始结束等）
    await show_multi()       # 多个模式，chunk 变成 (mode, payload)

if __name__ == '__main__':

    asyncio.run(main())
    from PIL import Image

    # 导出图为图片
    png_bytes = graph.get_graph().draw_mermaid_png()
    with open("agent_graph.png", "wb") as f:
        f.write(png_bytes)

    img = Image.open("agent_graph.png")
    img.show()

