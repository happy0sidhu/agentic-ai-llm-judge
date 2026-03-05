from agent.agent_loop import run_agent

if __name__ == "__main__":

    question = input("Ask: ")

    answer = run_agent(question)

    print("\nFinal Answer:\n", answer)