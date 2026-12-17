I ran `week1/agent.py` using Groq (`openai/gpt-oss-120b`) with `get_price` and `get_ratios` backed by `yfinance`, testing the main prompt: *"Is TCS more profitable than Infosys right now?"* as well as an out-of-scope query on ROE and revenue growth.

## What the LLM Got Right
- **Tool selection and ticker formatting:** For the profitability question, the model immediately called `get_ratios` for both `TCS.NS` and `INFY.NS` without wasting a call on `get_price`, correctly applying the `.NS` suffix for NSE-listed stocks.
- **No number hallucination:** It grounded its answer strictly in the tool outputs (`18.22%` profit margin for TCS vs. `16.217%` for Infosys) and reached the right conclusion that TCS is currently more profitable.
- **Handling missing capabilities:** When asked to compare ROE and revenue growth—metrics not provided by either tool—it refused to guess from memory and returned `numbers_used: {}`, stating the data was unavailable.
- **Structured output:** With `method="json_mode"` and explicit key instructions in the second pass of `agent.py`, it reliably returned valid JSON matching the `Verdict` Pydantic schema (`verdict`, `numbers_used`, `reasoning`).

## Where It Guessed, Struggled, or Had Blind Spots
- **Schema compliance needed explicit prompting:** The default `with_structured_output(Verdict)` call wasn't enough on its own; switching to `method="json_mode"` and spelling out the exact JSON keys in the follow-up prompt was necessary to keep the output format consistent.
- **Narrow definition of "profitability":** Because `get_ratios` only returns `profitMargins` (net profit margin), the model equated profitability solely with net margin without noting that operating margin, gross margin, or ROE were unavailable.
- **Blind trust in raw tool values:** In `numbers_used`, the model copied the unrounded float `16.217000000000002` verbatim from `get_ratios` (while rounding it to `16.217%` in `reasoning`). More broadly, `yfinance` fields can be quirky—for instance, `debtToEquity` comes back as `9.83` and `8.567` (percentage-style rather than `0.098` / `0.086`), which an LLM can easily misread without explicit units in the tool output.
- **Prompt dependency:** Without strict system instructions (*"Never guess numbers. Always call a tool to get data."*), the model defaults to stale pre-training knowledge rather than live market data.
