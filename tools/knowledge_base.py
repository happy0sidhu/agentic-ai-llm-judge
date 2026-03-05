def knowledge_base(query):

    kb = {
        "langfuse": "Langfuse is an observability platform for LLM applications.",
        "ai agent": "An AI agent perceives its environment and acts toward goals."
    }

    return kb.get(query.lower(), "knowledge not found")