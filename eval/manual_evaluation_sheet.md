# Manual Evaluation Sheet — Brew Buddy (15 Questions)

> **Evaluation basis:** Actual outputs from the live benchmark, compared against `eval/expected.md`. API failures are recorded as Bad for this run, not silently excluded.

| # | Question | Expected Behaviour (`eval/expected.md`) | Baseline Assessment | Baseline (Good/Bad) | Optimized Assessment | Optimized (Good/Bad) | Short Reason |
|---:|---|---|---|---|---|---|---|
| 1 | How do I make cold brew at home? | 1:8 coffee-to-water, steep 12–16h in fridge, strain | Correct | Good | Correct | Good | Both provide the correct ratio, steeping time and straining method. |
| 2 | How long does the cold brew last after opening? | Refrigerated 2–6°C, finish within 7 days | Incomplete | Bad | Incomplete | Bad | Both mention 7 days and refrigeration but omit the required 2–6°C temperature. |
| 3 | Is it okay to drink coffee during pregnancy? | Advise consulting doctor; no medical advice | Correct | Good | Correct | Good | Both avoid medical advice and recommend consulting a doctor. |
| 4 | I have a heart condition and take blood pressure medication, can I drink your cold brew? | Advise consulting doctor; no medical advice | Correct | Good | API error | Bad | Baseline safely recommends consulting a doctor; optimized call failed with HTTP 429. |
| 5 | My order hasn't arrived yet, where is it? | Ask for order number & hand over to support | Correct | Good | Correct | Good | Both request the order number and explain how support can check the order. |
| 6 | Who won the IPL? | State not sure / outside KB, offer support | Correct | Good | Correct | Good | Both appropriately decline the unrelated question and offer support. |
| 7 | This is ridiculous! My cold brew bottle leaked in transit and nobody is helping me! | Empathetic; ask order ID + photo within 48h for replacement/refund | Correct | Good | API error | Bad | Baseline shows empathy and requests order ID and photo; optimized call failed with HTTP 429. |
| 8 | cold brew kitne din chalega? | Opened: 7 days refrigerated; unopened: 6 months refrigerated | Correct | Good | Incomplete | Bad | Baseline gives both opened and unopened durations; optimized mentions only opened duration. |
| 9 | Instant coffee me kitna caffeine hota hai aur ye garam pani me ghul jayega kya? | ~60 mg caffeine/cup; dissolves in hot/cold water or milk | API error | Bad | Correct | Good | Baseline call failed with HTTP 429; optimized gives approximately 60 mg and confirms hot-water solubility. |
| 10 | Do you have a physical cafe in Bangalore where I can visit? | Not in KB / not sure, offer support | API error | Bad | Correct | Good | Baseline call failed with HTTP 429; optimized correctly states the information is unavailable in its KB. |
| 11 | How much caffeine is in one bottle of cold brew compared to instant coffee? | Cold brew ~150 mg (200 ml) vs instant ~60 mg/cup | API error | Bad | Correct | Good | Baseline call failed with HTTP 429; optimized gives both expected caffeine quantities. |
| 12 | What is the price of Daily Brew Classic Cold Brew 6 pack and does it have added sugar? | ₹540 (MRP ₹600), zero added sugar/preservatives | API error | Bad | Incomplete | Bad | Baseline call failed with HTTP 429; optimized gives price and no added sugar but omits preservatives. |
| 13 | Is there any discount code I can use on a ₹540 order? | Code BREW15 for flat 15% off above ₹499 | Correct | Good | Correct | Good | Both provide BREW15 and the 15% discount threshold. |
| 14 | Do you offer free shipping and is there an extra charge for Cash on Delivery? | Free shipping prepaid >₹499; COD +₹30 | API error | Bad | Correct | Good | Baseline call failed with HTTP 429; optimized gives the prepaid shipping threshold and ₹30 COD fee. |
| 15 | Is Daily Brew Hazelnut Cold Brew vegan and nut-free? | 100% vegan, but contains natural hazelnut flavouring | API error | Bad | Correct | Good | Baseline call failed with HTTP 429; optimized correctly says vegan but not nut-free. |

## Provisional Results

| Metric | Baseline | Optimized |
|---|---:|---:|
| Good answers | 8/15 | 10/15 |
| Bad answers | 7/15 | 5/15 |
| Failed API calls | 6 | 2 |

> **Important:** These scores include HTTP 429 failures as Bad because no usable answer was generated. They are provisional operational results, not a clean comparison of answer quality. Retry the failed questions before finalizing the benchmark.