"""Week 1: a tiny finance agent that uses tools and returns structured output."""
import os
import sys

from dotenv import load_dotenv
from langchain_core.messages import HumanMessage, SystemMessage, ToolMessage
from pydantic import BaseModel, Field

sys.path.append(os.path.dirname(__file__))
from tools import TOOLS  # noqa: E402

load_dotenv()


def get_llm():
    provider = os.getenv("LLM_PROVIDER", "groq").lower()
    if provider == "ollama":
        from langchain_ollama import ChatOllama
        return ChatOllama(model=os.getenv("OLLAMA_MODEL", "llama3.1"), temperature=0)
    from langchain_groq import ChatGroq
    return ChatGroq(model=os.getenv("GROQ_MODEL", "openai/gpt-oss-120b"), temperature=0)


class Verdict(BaseModel):
    """The agent's final structured answer."""
    verdict: str = Field(description="Short answer to the question")
    numbers_used: dict = Field(description="The exact numbers the answer is based on")
    reasoning: str = Field(description="One-line explanation")


SYSTEM = (
    "You are a careful equity research analyst covering Indian stocks. "
    "Never guess numbers. Always call a tool to get data. NSE tickers end in .NS."
)


def run(question: str, max_steps: int = 6) -> Verdict:
    llm = get_llm()
    llm_tools = llm.bind_tools(TOOLS)
    tool_map = {t.name: t for t in TOOLS}
    messages = [SystemMessage(SYSTEM), HumanMessage(question)]

    for _ in range(max_steps):
        ai = llm_tools.invoke(messages)
        messages.append(ai)
        if not ai.tool_calls:
            break
        for call in ai.tool_calls:
            print(f"  [tool] {call['name']}({call['args']})")
            try:
                result = tool_map[call["name"]].invoke(call["args"])
            except Exception as e:  # e.g. get_ratios not finished yet
                result = {"error": str(e)}
            messages.append(ToolMessage(content=str(result), tool_call_id=call["id"]))

    # Second pass: force the final answer into our Pydantic schema
    return llm.with_structured_output(Verdict, method="json_mode").invoke(
        messages + [HumanMessage(
            "Using only the information gathered above, return a valid JSON object with these exact keys:\n"
            '- "verdict": short answer string\n'
            '- "numbers_used": JSON object of the exact numbers used (or {} if unavailable)\n'
            '- "reasoning": one-line explanation string'
        )]
    )



if __name__ == "__main__":
    q = sys.argv[1] if len(sys.argv) > 1 else "Is TCS more profitable than Infosys right now?"
    print(f"Q: {q}")
    answer = run(q)
    print(answer.model_dump_json(indent=2))
