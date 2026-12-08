# V3 check: were the V1 and V2 differences carried into the cost data? (8 Dec 2026)

Every claim that V1 (prices) or V2 (scores) marked DIFFERENT, PARTLY DIFFERENT or NOT ON PAGE,
checked against `cost_model/data.py`, `cost_model/tasks.py` and `options_costs.csv`.

| Source | Claim | V1/V2 finding | Value now in the cost data | Effect on the paper |
|---|---|---|---|---|
| V1 E | Gemma 4 31B hosted $0.20/$0.40 | $0.10/$0.34 cheapest listing | 0.10 / 0.34 (`gemma31`), 0.20/0.40 kept as the "higher listing" | Corrected; used in Tables 2, 4, 5, 8 |
| V1 E | Gemma 4 26B-A4B $0.0765/$0.255 | $0.04/$0.15 | 0.04 / 0.15 (`gemma26`) | Corrected; Table 2 grounded answers |
| V1 E | Qwen3.8-27B $0.15/$1.875 | $0.035/$1.50 | 0.035 / 1.50 (`qwen27`) | Corrected; Table 2 document parsing |
| V1 E | Llama 3.3 70B $0.59/$0.79 | $0.10/$0.32 | 0.10 / 0.32 (`llama70`) | Corrected; grounded answers (not the cheapest passing option) |
| V1 E | GLM-5.3-Flash $0.15/$0.50 | OpenRouter headline $0.0335/$0.083; Friendli and Together list $0.15/$0.50 | 0.15 / 0.50 (provider listing), cheaper listing recorded as `alt` | None: GLM-5.3-Flash scores 35.5 on its only task, below the bar |
| V1 E | Kimi K3.1 Pro $2/$10 | OpenRouter headline $0.2878/$8.195; Moonshot Highspeed $4/$20 | 2.00 / 10.00 (`kimi`) | None: Kimi is not an option in any task in `options_costs.csv` |
| V1 D | Gemini 3.5 Flash $1.50/$9.00 | Not on the AI Studio pricing page | 1.50 / 9.00, sourced to the Vertex AI pricing page (`vertex_price`) | None: the Vertex AI page lists Gemini 3.5 Flash at $1.50 input and $9.00 output (global), re-checked 8 Dec 2026 |
| V1 L | Exchange rate Tk 124.42 on 10 Nov | Latest rate 26 Oct 2026: Tk 123.75 | 123.75 | Corrected; Section 1 and Table 1 note |
| V1 H | RTX 5060 Ti average $896 | Range confirmed; average not stated on page | 896 = mean of the four listings | None |
| V2 8 | LeafNet DenseNet121 94.27 | 94.27 is healthy-vs-diseased; disease classification is 94.12 | 94.1 (`tasks.py`, crop-leaf disease) | Corrected; Table 2 |
| V2 18 | Bangla token ratio 2.11 clean subset | 2.11 is Tier 1 only; Tiers 2-3 are 1.79 | Paper reports "1.79 to 2.11 on the clean-Bangla subset" and uses 2.0 | Corrected in the text |

Result: every difference that affects a reported figure is carried into the cost data. The two
prices left at a provider's own listing (GLM-5.3-Flash, Kimi K3.1 Pro) affect no reported result.
