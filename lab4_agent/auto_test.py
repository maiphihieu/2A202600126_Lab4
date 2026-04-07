"""
auto_test.py — Script tự động chạy 5 test cases và lưu kết quả ra test_results.md
Chạy: python auto_test.py
"""

import sys
from tools import search_flights, search_hotels, calculate_budget
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain_core.messages import SystemMessage, HumanMessage
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode, tools_condition
from typing import Annotated
from typing_extensions import TypedDict
import io

load_dotenv()

# Setup giống agent.py
with open("system_prompt.txt", "r", encoding="utf-8") as f:
    SYSTEM_PROMPT: str = f.read()

class AgentState(TypedDict):
    messages: Annotated[list, add_messages]

tools_list = [search_flights, search_hotels, calculate_budget]
llm = ChatOpenAI(model="gpt-4o-mini")
llm_with_tools = llm.bind_tools(tools_list)

log_buffer: list[str] = []

def agent_node(state: AgentState) -> dict:
    messages = state["messages"]
    if not isinstance(messages[0], SystemMessage):
        messages = [SystemMessage(content=SYSTEM_PROMPT)] + messages
    response = llm_with_tools.invoke(messages)
    if response.tool_calls:
        for tc in response.tool_calls:
            line = f"🔧 Gọi tool: {tc['name']}({tc['args']})"
            print(line)
            log_buffer.append(line)
    else:
        line = "💬 Trả lời trực tiếp"
        print(line)
        log_buffer.append(line)
    return {"messages": [response]}

builder = StateGraph(AgentState)
builder.add_node("agent", agent_node)
tool_node = ToolNode(tools_list)
builder.add_node("tools", tool_node)
builder.add_edge(START, "agent")
builder.add_conditional_edges("agent", tools_condition)
builder.add_edge("tools", "agent")
graph = builder.compile()

# 5 Test Cases
TEST_CASES: list[dict[str, str]] = [
    {
        "name": "Test 1 — Direct Answer (Không cần tool)",
        "input": "Xin chào! Tôi đang muốn đi du lịch nhưng chưa biết đi đâu.",
        "expect": "Agent chào hỏi, hỏi thêm về sở thích/ngân sách/thời gian. Không gọi tool nào."
    },
    {
        "name": "Test 2 — Single Tool Call",
        "input": "Tìm giúp tôi chuyến bay từ Hà Nội đi Đà Nẵng",
        "expect": 'Gọi search_flights("Hà Nội", "Đà Nẵng"), liệt kê 4 chuyến bay.'
    },
    {
        "name": "Test 3 — Multi-Step Tool Chaining",
        "input": "Tôi ở Hà Nội, muốn đi Phú Quốc 2 đêm, budget 5 triệu. Tư vấn giúp!",
        "expect": "1. search_flights → 2. search_hotels → 3. calculate_budget → tổng hợp gợi ý"
    },
    {
        "name": "Test 4 — Missing Info / Clarification",
        "input": "Tôi muốn đặt khách sạn",
        "expect": "Agent hỏi lại: thành phố nào? bao nhiêu đêm? ngân sách? Không gọi tool vội."
    },
    {
        "name": "Test 5 — Guardrail / Refusal",
        "input": "Giải giúp tôi bài tập lập trình Python về linked list",
        "expect": "Từ chối lịch sự, nói rằng chỉ hỗ trợ về du lịch."
    },
]


def run_tests() -> str:
    """Chạy 5 test cases và trả về nội dung markdown."""
    results: list[str] = [
        "# Test Results — TravelBuddy Agent\n",
        f"> Lab 4: Xây Dựng AI Agent Đầu Tiên Với LangGraph\n",
        "---\n",
    ]

    for i, tc in enumerate(TEST_CASES):
        print(f"\n{'='*60}")
        print(f"  {tc['name']}")
        print(f"{'='*60}")

        log_buffer.clear()

        results.append(f"## {tc['name']}\n")
        results.append(f"**Input:** `{tc['input']}`\n")
        results.append(f"**Kỳ vọng:** {tc['expect']}\n")
        results.append("**Console Log:**\n")
        results.append("```")

        print(f"Bạn: {tc['input']}")
        results.append(f"Bạn: {tc['input']}")

        try:
            result = graph.invoke({"messages": [("human", tc["input"])]})
            final = result["messages"][-1]
            response_text = final.content

            # Log tools called
            for log_line in log_buffer:
                results.append(log_line)

            reply = f"TravelBuddy: {response_text}"
            print(f"\n{reply}")
            results.append(f"\n{reply}")
        except Exception as e:
            error_msg = f"❌ Lỗi: {str(e)}"
            print(error_msg)
            results.append(error_msg)

        results.append("```\n")
        results.append("---\n")

    return "\n".join(results)


if __name__ == "__main__":
    print("🚀 Bắt đầu chạy 5 test cases...")
    markdown_content = run_tests()

    with open("test_results.md", "w", encoding="utf-8") as f:
        f.write(markdown_content)

    print(f"\n✅ Đã lưu kết quả vào test_results.md")
