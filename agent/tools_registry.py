from tools.calculator import calculator
from tools.weather import weather
from tools.knowledge_base import knowledge_base

TOOLS = {
    "calculator": calculator,
    "weather": weather,
    "knowledge_base": knowledge_base
}

def get_tool(name):
    return TOOLS.get(name)