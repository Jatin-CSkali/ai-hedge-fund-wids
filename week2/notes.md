# Week 2 Notes

I picked **Titan** and used its Annual Report 2025-26. It has 472 pages and became 1,287 chunks. The page numbers below are PDF pages (printed page + 2).

`embed` and `search` in `DenseRetriever` are done and the tests pass. I didn't do the hybrid search stretch goal.

**What chunking broke**
- Tables are the biggest problem. All the columns get mixed into one line of numbers, so you can't tell which year a number is from.
- The header and footer text ("Financial Statements, Statutory Reports, Corporate Overview...") ends up inside a lot of chunks.
- The ₹ sign becomes a backtick, and on some pages it becomes "H" or "C".
- On the designed pages the order gets messed up. Page 8 reads "3,603 Number of Stores", with the number before its label.
- Some chunks start in the middle of a word, like "ral Meetings".

**BM25 vs dense (10 questions, k=5)**

| | hit@5 | MRR |
|---|---|---|
| BM25 | 60% | 0.433 |
| Dense | 90% | 0.650 |

- Dense won because it understands meaning. For "how many people quit" it found the attrition page. BM25 got 0 out of 3 on the questions I worded differently from the report, dense got 2.
- BM25 was still better at ranking when the exact words were in the report, like operating cash flow and permanent employees.
- Both missed the question about money spent on teaching staff. That answer is just one line inside a big table.
- With chunk size 800, BM25 went up to 70% but dense dropped to 80%, so I stayed with 1200.
- 10 questions is a small test. One question changes the score by 10%.

**Running the analyst**
- It kept failing on Groq's free limit (8,259 tokens needed, limit is 8,000). The smaller model and chunk size 800 didn't fix it. It finally ran with 4 steps instead of 6.
- Because of that it only did 4 searches, and never looked for cash flow or outlook.

**Citation check: only 1 out of 5 fully correct**

| Claim | Page | Is it right? |
|---|---|---|
| Revenue ₹87,584 crore, up from ₹60,456 crore | 375 | Yes, consolidated |
| Profit before tax ₹6,198 crore | 313 | Right number, but it's standalone and the model didn't say so. Consolidated is ₹6,801 crore |
| Net profit ratio 5.97% | 359 | Right number, but standalone again |
| Lease liabilities ₹2,142 crore, "off-balance-sheet" | 323 | Right number, but they are on the balance sheet |
| Long-term borrowings ₹93,595 crore | 421 | Totally wrong |

The last one is my favourite mistake. The table says "93 595", which means ₹93 crore this year and ₹595 crore last year. The model joined them and got ₹93,595 crore, which is more than Titan's whole revenue! So the debt actually went down a lot, but the model called it a "sizable debt burden" and used it to justify its neutral rating, with 0.9 confidence.

The script said all citations were fine, because it only checks if the page was retrieved and not if the number is really there.

**One idea to make it better**

Check the numbers too, not just the pages. If a number in the claim isn't on the page it cites, flag it. 93,595 isn't anywhere in the report, so this would have caught it.
