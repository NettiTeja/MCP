import asyncio
import os
from flask import Flask, request, jsonify
from uuid import uuid4

from langchain_mcp_adapters.client import MultiServerMCPClient
# from langgraph.prebuilt import create_react_agent
from langchain.agents import create_agent
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.checkpoint.memory import InMemorySaver  # ✅ NEW
from dotenv import load_dotenv
load_dotenv()

app = Flask(__name__)
loop = asyncio.new_event_loop()
asyncio.set_event_loop(loop)
# -----------------------------
# SETUP
# -----------------------------
os.environ["GOOGLE_API_KEY"] = os.getenv("GOOGLE_API_KEY")

# ✅ MEMORY CHECKPOINTER
checkpointer = InMemorySaver()


async def create_agent_memory():
    client = MultiServerMCPClient(
        {
            "local-mcp": {
                "url": "http://127.0.0.1:8000/sse",
                "transport": "sse",
            }
        }
    )

    tools = await client.get_tools()

    llm = ChatGoogleGenerativeAI(
        model="gemini-2.5-flash-lite",
        temperature=0
    )

    prompt = """You are a helpful assistant.

IMPORTANT:
-use the tools when it's necessary to answer the question.
-you can answer question based on the previous conversation and tool results.
- Always respond with a final answer after using a tool.
- Do NOT stop after calling a tool.
- Convert tool results into a human-readable response.
"""

    # ✅ Attach checkpointer here
    agent = create_agent(
        model=llm,
        tools=tools,
        system_prompt=prompt,
        checkpointer=checkpointer
    )

    return agent






# -----------------------------
# API ENDPOINT
# -----------------------------
@app.route("/ask", methods=["POST"])
def ask():
    data = request.json

    question = data.get("question")
    session_id = data.get("session_id", "default")  # 👈 important

    if not question:
        return jsonify({"error": "Question is required"}), 400

    thread_id =session_id

    async def run():
        agent = await create_agent_memory()

        result = await agent.ainvoke(
            {"messages": [{"role": "user", "content": question}]},
            config={"configurable": {"thread_id": thread_id}}  # ✅ MEMORY LINK
        )

        return result["messages"][-1].content

    try:
        answer = loop.run_until_complete(run())

        return jsonify({
            "session_id": session_id,
            "thread_id": thread_id,
            "question": question,
            "answer": answer
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 500


# -----------------------------
# HEALTH CHECK
# -----------------------------
@app.route("/", methods=["GET"])
def home():
    return jsonify({"status": "MCP AI API with memory running"})


# -----------------------------
# RUN
# -----------------------------
if __name__ == "__main__":
    app.run(debug=True, port=5000)