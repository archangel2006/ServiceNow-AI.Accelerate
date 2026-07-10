import os
from langchain_anthropic import ChatAnthropic
from langchain_core.messages import HumanMessage

# Set your key in your shell BEFORE running — do not hardcode it here:
#   export ANTHROPIC_API_KEY="sk-ant-..."     (mac / linux)
#   setx  ANTHROPIC_API_KEY "sk-ant-..."      (windows — restart your terminal after)
assert os.environ.get("ANTHROPIC_API_KEY"), "Set ANTHROPIC_API_KEY in your shell first."

# One shared model, used by every step below
model = ChatAnthropic(model="claude-sonnet-4-6", temperature=0)