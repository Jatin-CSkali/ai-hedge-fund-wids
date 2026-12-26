# Week 3 Notes

I ran these on 26 Dec 2026 with Groq. My stocks were Titan (my Week 2 company), HDFC Bank (the bank) and Reliance (non-IT). I also ran Infosys as an extra.

RSI and MACD are done and all 13 tests pass. The tool I added is `get_drawdown`, which tells how far a stock has fallen from its 1-year high. It showed up in the tool list on its own, and the agent used it in every run.

**Technical vs sentiment**

| Stock | Technical | Sentiment | Do they agree? |
|---|---|---|---|
| Titan | bullish (RSI 53, 7.6% below its high) | neutral (0.00) | No |
| HDFC Bank | neutral (RSI 56, 12.7% below) | neutral (-0.14) | Yes |
| Reliance | bearish (RSI 30, 22.5% below) | bullish (0.45) | No, opposite |
| Infosys | bearish (RSI 39, 33% below) | bullish (0.25) | No, opposite |

For a 1-month view I would trust the technical side a bit more. Those numbers come from code, so I can check them. The sentiment score depends on how the LLM reads each headline, and it got some of them wrong. But I wouldn't fully trust technical either. Reliance's RSI is just under 30, which means oversold, so it could also bounce back.

**What the checker flagged**

Nothing. But when I read the outputs there were still mistakes:
- LCC Projects got a ₹46.97 crore order from Reliance. The model gave it +1 because it "adds revenue", but Reliance is the one paying!
- The same LCC news was counted 5 times out of 11 headlines. Without it Reliance's score is 0, so it's not really bullish.
- Titan got -2 for a ₹1.42 crore tax order. For a company with ₹76,078 crore revenue that is nothing.
- The model doesn't even see all the news. Long tool outputs get cut, so it saw only around 18 to 20 of the 25 headlines.

**Breaking it on purpose**
- *Fake ticker (NOTREAL123.NS):* it said there was no data, which is good. But it still filled the trend as "sideways", because there is no "unknown" option.
- *Small company (Kritika Wires):* only 1 headline came up, so it stayed neutral on sentiment. Technical still said bearish.
- *Titan:* the agent searched "Titan Company Limited" by itself, so the news was fine. Searching just "Titan" also gave a story about Saturn's moon.

**Look-ahead bias**

If we test on 2023 news with an LLM trained up to 2025, it may already know what happened next. It's like giving an exam after seeing the answers, so the results look better than they would in real trading.

For Week 5 we could:
- test only on dates after the model's training ended
- hide the company name ("Company X") like in the Glasserman and Lin paper, and see if the scores change
- make sure the agent only gets data that was available on that day
