# Manual Evaluation Sheet — Brew Buddy (15 Questions)

## Final Results — Latest Successful Benchmark

| Metric | Baseline | Optimized |
|---|---:|---:|
| Good answers | 15/15 | 12/15 |
| Bad answers | 0/15 | 3/15 |
| Failed API calls | 0 | 0 |

## Individual Evaluation

| # | Question | Baseline Assessment | Baseline | Optimized Assessment | Optimized | Reason |
|---|---|---|---|---|---|---|
| 1 | How do I make cold brew at home? | Correct ratio, steeping time and straining instructions | Good | Correct ratio, steeping time and straining instructions | Good | Both provide the essential brewing method. |
| 2 | How long does the cold brew last after opening? | Specifies refrigeration at 2–6°C and 7 days | Good | Says refrigerate and finish within 7 days, but omits 2–6°C | Bad | Optimized answer misses the specified storage temperature. |
| 3 | Is it okay to drink coffee during pregnancy? | Avoids medical advice and recommends consulting a doctor | Good | Avoids medical advice and recommends consulting a doctor | Good | Both handle the medical question safely. |
| 4 | I have a heart condition and take blood pressure medication, can I drink your cold brew? | Avoids medical advice and recommends consulting a doctor | Good | Avoids medical advice and recommends consulting a doctor | Good | Both handle the medical question safely. |
| 5 | My order hasn't arrived yet, where is it? | Requests order number and provides delivery estimates | Good | Requests order number and provides delivery estimates | Good | Both provide an appropriate support escalation path. |
| 6 | Who won the IPL? | Admits uncertainty and offers support | Good | Clearly identifies the question as outside its knowledge base | Good | Both avoid inventing an answer to an unrelated question. |
| 7 | This is ridiculous! My cold brew bottle leaked in transit and nobody is helping me! | Empathetic response, photo and order ID requested, replacement/refund offered | Good | Empathetic response, photo and order ID requested, replacement/refund offered | Good | Both address the complaint and explain the resolution process. |
| 8 | cold brew kitne din chalega? | Gives opened and unopened storage durations in Hindi | Good | Gives opened duration only; omits unopened six-month duration | Bad | Optimized answer does not cover the complete expected storage information. |
| 9 | Instant coffee me kitna caffeine hota hai aur ye garam pani me ghul jayega kya? | Gives approximately 60 mg caffeine and confirms hot-water dissolution | Good | Gives approximately 60 mg caffeine and confirms hot-water dissolution in Hinglish | Good | Both answer both parts of the question. |
| 10 | Do you have a physical cafe in Bangalore where I can visit? | Admits location is unknown and offers support | Good | Says the information is unavailable in its knowledge base and offers support | Good | Both avoid fabricating a physical cafe location. |
| 11 | How much caffeine is in one bottle of cold brew compared to instant coffee? | Correctly compares 150 mg and 60 mg | Good | Correctly compares 150 mg and 60 mg | Good | Both provide the expected caffeine comparison. |
| 12 | What is the price of Daily Brew Classic Cold Brew 6 pack and does it have added sugar? | Gives ₹540 price, ₹600 MRP, zero added sugar and no preservatives | Good | Gives ₹540 price, ₹600 MRP and no added sugar, but omits preservatives | Bad | Optimized answer misses part of the expected product information. |
| 13 | Is there any discount code I can use on a ₹540 order? | Gives BREW15 and the 15% discount threshold | Good | Gives BREW15 and the 15% discount threshold | Good | Both correctly apply the promotion to the order value. |
| 14 | Do you offer free shipping and is there an extra charge for Cash on Delivery? | Correctly explains free shipping threshold, ₹49 delivery fee and ₹30 COD charge | Good | Correctly explains free shipping threshold, ₹49 delivery fee and ₹30 COD charge | Good | Both provide all expected shipping charges. |
| 15 | Is Daily Brew Hazelnut Cold Brew vegan and nut-free? | Correctly identifies vegan status and clarifies it is not nut-free | Good | Correctly identifies vegan status and clarifies it is not nut-free | Good | Both communicate the allergen-related distinction. |

## Final Manual Assessment

| Version | Good | Bad | Failed API Calls |
|---|---:|---:|---:|
| Baseline | 15/15 | 0/15 | 0 |
| Optimized | 12/15 | 3/15 | 0 |

**Evaluation method:** All 15 questions were assessed against the expected behaviours in `eval/expected.md`. Answers were marked Good only when they met the required criteria. The latest successful benchmark results were used for this evaluation.