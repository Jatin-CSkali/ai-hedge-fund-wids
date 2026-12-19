# Week 1 Notes

I tested `week1/agent.py` using Groq (`openai/gpt-oss-120b`) on *"Is TCS more profitable than Infosys right now?"* and a couple of follow-up checks.
- Initially Faced some bugs in the code , completed the remaining code .
- Got to know yf.Ticker(ticker).info() can help us for the required data .
- Learned about use of *'@tool'*
- Got this as the final answer from *'Agent'*
```
Q: Is TCS more profitable than Infosys right now?
  [tool] get_ratios({'ticker': 'TCS.NS'})
  [tool] get_ratios({'ticker': 'INFY.NS'})
{
  "verdict": "TCS is more profitable than Infosys",
  "numbers_used": {
    "TCS_profit_margin_pct": 18.22,
    "Infosys_profit_margin_pct": 16.217000000000002
  },
  "reasoning": "TCS has a higher profit margin (18.22% vs 16.217%)"
}
```

**What it got right**
- It picked `get_ratios` right away for both `TCS.NS` and `INFY.NS` (skipping `get_price` since it wasn't needed) and correctly added the `.NS` suffix on its own.
- It didn't make up numbers—it compared the actual profit margins from `yfinance` (`18.22%` for TCS vs `16.217%` for Infosys) and gave the right verdict.
- When I tested it on metrics our tools don't have (ROE and revenue growth), it honestly said the data wasn't available and returned `{}` instead of guessing.

**Where it fell short or needed help**
- Getting clean Pydantic output wasn't automatic; I had to switch to `method="json_mode"` and explicitly list the JSON keys in the prompt so the model wouldn't break the format.
- It judged "more profitable" purely on net profit margin (`profitMargins`) because that's all `get_ratios` returns, without noting that operating margin or ROE were missing.
- It blindly copies raw tool quirks—like keeping `16.217000000000002` unrounded in `numbers_used`, and trusting `yfinance` fields like `debtToEquity` (`9.83` / `8.567`), which look like percentages rather than ratios and could easily confuse the model if not labelled properly.
