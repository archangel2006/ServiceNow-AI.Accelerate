import json
import time
from pathlib import Path
from typing import Annotated, TypedDict

from dotenv import load_dotenv
load_dotenv()

from langchain_anthropic import ChatAnthropic
from langchain_core.messages import AIMessage, HumanMessage, SystemMessage, ToolMessage
from langchain_core.tools import tool
from langgraph.graph import END, StateGraph
from langgraph.graph.message import add_messages


class AgentState(TypedDict):
    messages: Annotated[list, add_messages]
    iterations: int


model = ChatAnthropic(model="claude-sonnet-4-6", temperature=0)
print("model initialized:", model.model)