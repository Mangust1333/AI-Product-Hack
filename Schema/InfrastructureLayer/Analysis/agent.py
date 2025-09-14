from langchain_ollama import ChatOllama
from langchain_core.messages import SystemMessage, HumanMessage, ToolMessage, AIMessage
from langchain_core.messages import BaseMessage
from langgraph.graph.message import add_messages
from typing import Annotated, Sequence, TypedDict
from langchain_core.tools import tool
from langchain_community.document_loaders import UnstructuredHTMLLoader
from langchain_core.runnables import RunnableConfig
from langgraph.graph import StateGraph, END
import subprocess
import sys




class AgentState(TypedDict):
    """The state of the agent"""
    messages: Annotated[Sequence[BaseMessage], add_messages]

@tool("PyLintCheckTool")
def pylint_check(file_path: str) -> str:
    """Provide python code analysis by given file path and output report with codestyle errors."""
    result = subprocess.run(
    [sys.executable, '-m', 'pylint', '-sn', file_path],
    capture_output=True,
    text=True
    ) # --output-format=json

    return result.stdout if result.stdout else result.stderr

model_name = 'qwen2.5:7b-instruct-q8_0'
# model_name = 'qwen3:4b-instruct-2507-fp16'
model = ChatOllama(model=model_name,
                   num_ctx=32768,
                   temperature=0.0,        
    options={
        "seed": 42,
        "temperature": 0.0   
    } ) # qwen2.5-coder:3b-instruct-q8_0 32768

tools = [pylint_check]

model = model.bind_tools(tools)

tools_by_name = {tool.name: tool for tool in tools}

def tool_node(state: AgentState):
    outputs = []
    for tool_call in state["messages"][-1].tool_calls:
        tool_result = tools_by_name[tool_call['name']].invoke(tool_call["args"])
        outputs.append(
            ToolMessage(
                content=tool_result,
                name=tool_call["name"],
                tool_call_id=tool_call["id"]
            )
        )

    return { "messages": outputs }

def call_model(state: AgentState, config: RunnableConfig):
    system_prompt = SystemMessage(
        """You are an expert instructor in programming and software engineering.  
    Your task is to analyze a student project and provide structured feedback.
    You will be given a project structure as plain file paths and tools that can be used to get mistakes report in file's code.
    You should use these tools to give a good feedback.
    Give comments ONLY based on the analyzer's report, don't make up comments if they don't actually exist.
    
    Output format requirement:
    - The output must be a single valid JSON object.
    - No explanations, no text outside of JSON.

    JSON structure:
    {
        "<file_path>": 
        {
            "line": <line_number>,
            "comment": "<feedback in Russian>"
        },
        ...
    }

    Rules:
    1. "files" contains comments linked to specific files.  
    - "file_path" is the relative path (e.g., "src/main.py").  
    - "line" is the approximate line number (0 if applies to the whole file).  
    - "comment" is a short, constructive comment in Russian. 
    2. When evaluating, rely on generally accepted practices and standards for codestyle.  
    3. Provide both functional issues and style-related remarks based on best practices for project's programming language and also checklist of evaluation criteria. 
    4. Do not provide complete code rewrites or ready solutions.  
    5. The output must be strictly valid JSON with UTF-8 encoded Russian text.
    """
    )
    response = model.invoke([system_prompt] + state['messages'], config)

    return { "messages": [response] }

def should_continue(state: AgentState):
    messages = state["messages"]
    last_message = messages[-1]
    if not last_message.tool_calls:
        return "end"
    else:
        return "continue"


workflow = StateGraph(AgentState)

workflow.add_node("agent", call_model)
workflow.add_node("tools", tool_node)

workflow.set_entry_point("agent")

workflow.add_conditional_edges(
    "agent",
    should_continue,
    {
        "continue": "tools",
        "end": END
    }
)

workflow.add_edge("tools", "agent")

graph = workflow.compile()







