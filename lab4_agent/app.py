"""
app.py — Flask Web Server cho TravelBuddy Agent
Giao diện web chạy trên localhost:5000
"""

from flask import Flask, render_template, request, jsonify
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode, tools_condition
from langchain_openai import ChatOpenAI
from langchain_core.messages import SystemMessage, HumanMessage, AIMessage
from typing import Annotated
from typing_extensions import TypedDict
from tools import search_flights, search_hotels, calculate_budget
from dotenv import load_dotenv
import traceback

load_dotenv()

# ================================================================
# Agent Setup (giống agent.py)
# ================================================================

with open("system_prompt.txt", "r", encoding="utf-8") as f:
    SYSTEM_PROMPT: str = f.read()


class AgentState(TypedDict):
    messages: Annotated[list, add_messages]


tools_list = [search_flights, search_hotels, calculate_budget]
llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)
llm_with_tools = llm.bind_tools(tools_list)


def agent_node(state: AgentState) -> dict:
    messages = state["messages"]
    if not isinstance(messages[0], SystemMessage):
        messages = [SystemMessage(content=SYSTEM_PROMPT)] + messages
    response = llm_with_tools.invoke(messages)

    if response.tool_calls:
        for tc in response.tool_calls:
            print(f"🔧 Gọi tool: {tc['name']}({tc['args']})")
    else:
        print("💬 Trả lời trực tiếp")

    return {"messages": [response]}


# Build graph
builder = StateGraph(AgentState)
builder.add_node("agent", agent_node)
builder.add_node("tools", ToolNode(tools_list))
builder.add_edge(START, "agent")
builder.add_conditional_edges("agent", tools_condition)
builder.add_edge("tools", "agent")
graph = builder.compile()

# ================================================================
# Flask App
# ================================================================

app = Flask(__name__)

# Lưu lịch sử chat cho mỗi session (đơn giản dùng biến global)
chat_history: list = []


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/chat", methods=["POST"])
def chat():
    global chat_history
    try:
        data = request.get_json()
        user_message = data.get("message", "").strip()

        if not user_message:
            return jsonify({"error": "Tin nhắn trống"}), 400

        # Thêm tin nhắn user vào history
        chat_history.append(("human", user_message))

        # Gọi agent
        result = graph.invoke({"messages": chat_history})

        # Lấy response cuối cùng
        final_message = result["messages"][-1]
        bot_response = final_message.content

        # Cập nhật history — chỉ giữ human + ai (bỏ tool messages tránh lỗi tool_call_id)
        chat_history = [
            (msg.type, msg.content)
            for msg in result["messages"]
            if msg.type in ("human", "ai") and msg.content
        ]

        return jsonify({"response": bot_response})

    except Exception as e:
        traceback.print_exc()
        return jsonify({"error": f"Lỗi: {str(e)}"}), 500


@app.route("/api/reset", methods=["POST"])
def reset():
    global chat_history
    chat_history = []
    return jsonify({"status": "ok"})


if __name__ == "__main__":
    print("=" * 60)
    print("🌍 TravelBuddy Web — http://localhost:5000")
    print("=" * 60)
    app.run(debug=True, port=5000)
