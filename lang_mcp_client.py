
import asyncio
import os

from langchain_openai import ChatOpenAI
from langchain_mcp_adapters.client import MultiServerMCPClient
from langgraph.prebuilt import create_react_agent
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_groq import ChatGroq
from dotenv import load_dotenv
load_dotenv()


async def main(question: str):

    # Connect to MCP server
    client = MultiServerMCPClient(
        {
            "local-mcp": {
                "url": "http://127.0.0.1:8000/sse",
                "transport": "sse",
            },
            "lang-chain-mcp":{
                "url": "https://docs.langchain.com/mcp",
                "transport": "http",
            },
            "deepwiki-mcp":{
                "url": "https://mcp.deepwiki.com/mcp",
                "transport": "http",
            }
        }
    )

    # Load MCP tools automatically
    tools = await client.get_tools()

    # LLM
    # os.environ["OPENAI_API_KEY"] = os.getenv("OPENAI_API_KEY")
    os.environ["GOOGLE_API_KEY"] = os.getenv("GOOGLE_API_KEY")
    # llm = ChatOpenAI(model="gpt-5-nano")#gpt-5-nano
    llm = ChatGoogleGenerativeAI(
        model="gemini-2.5-flash-lite",
        temperature=0
    )
    # llm = ChatGroq(
    #     api_key=os.getenv("GROQ_API_KEY"),

    #     model="llama-3.3-70b-versatile",
    #     temperature=0
    # )
    
    prompt = """ You are a helpful assistant.

IMPORTANT:
- Always respond with a final answer after using a tool.
- Do NOT stop after calling a tool.
- Convert tool results into a human-readable response. """
    # Create agent
    agent = create_react_agent(model=llm, tools=tools,prompt=prompt)

    # Ask question
    result = await agent.ainvoke(
        {"messages": [{"role": "user", "content": question}]}
    )

    print(result)
    for message in result["messages"]:
        message.pretty_print()
    # result["messages"][0].pretty_print()
    # print("length of messages:" ,len(result["messages"]))
    # if len(result["messages"])>2:
    #     result["messages"][1].pretty_print()
    # result["messages"][-1].pretty_print()


# asyncio.run(main())

while True:
    question = input("Ask a question: ")
    if question.lower() in ["exit", "quit","stop"]:
        break
    asyncio.run(main(question))