# Scopus search log

Supports the "Search scope" paragraph in Section 2 of the paper, which states that no
comparable cost study was found.

- **Database:** Scopus, Advanced document search (Boolean, `TITLE-ABS-KEY`)
- **Date run:** 7 November 2026
- **Run by:** K M Wahiduzzaman Fahad, through BRAC University library access
- **Screening:** every record was screened by title and abstract. A record counted as directly
  comparable if it compared at least two deployment routes (offshore API, rented cloud GPU,
  owned hardware, small local model) on cost, or priced LLM use for organisations in
  Bangladesh or for Bangla.

## Search strings and results

| # | Theme | Scopus string | Year limit | Found | Screened | Directly comparable |
|---|---|---|---|---|---|---|
| 1 | LLM cost in Bangladesh | `TITLE-ABS-KEY(("large language model*" OR LLM*) AND (cost* OR "total cost of ownership" OR "break-even" OR pricing) AND (Bangladesh OR Bangla OR Bengali))` | see note | 26 (2023-2026; 3 are conference front matter) | 26 | 0 |
| 2 | Deployment routes compared in developing economies | `TITLE-ABS-KEY(("large language model*" OR LLM*) AND ("on-premise" OR "self-host*" OR "local deployment" OR edge) AND (API OR cloud) AND (cost* OR economic*) AND ("developing countr*" OR "Global South" OR LMIC* OR "low-income"))` | see note | 0 | 0 | 0 |
| 3 | Bangla token cost | `TITLE-ABS-KEY((tokeni* OR "token cost" OR "tokenization premium") AND (Bangla OR Bengali) AND ("language model*" OR LLM*))` | none | 24 (2010-2026) | 24 | 0 |

Total: 50 records screened; none compared API and owned-hardware deployment on cost or priced
LLM use for organisations in Bangladesh.

## Adjacent papers found by the searches

These did not meet the comparability rule but are relevant; the first three and the last are
discussed in the paper or its working notes.

| Paper | What it found | Relevance |
|---|---|---|
| Chowdhury et al. (2024), ICCIT 2024, doi:10.1109/ICCIT64611.2024.11021969 | Open Llama-3 matched GPT-4 on extracting road-accident records from Bangladeshi newspapers and was called cost-effective | Asserts but does not measure a cost advantage (cited in Section 2.1) |
| Islam and Ameen (2025), COMPAS 2025, doi:10.1109/COMPAS67506.2025.11381789 | LoRA fine-tuning of 3-7B models on one consumer GPU for Bengali hate speech | Local small-model feasibility (cited in Section 2.1) |
| Al Raiyan et al. (2025), CCIS, doi:10.1007/978-3-032-11355-9_26 | Bangladeshi legal RAG system said to support cost-effective local deployment through Ollama | Asserts but does not measure a cost advantage |
| Alam et al. (2026), LNCS, doi:10.1007/978-3-032-14107-1_38 | GPT-4 led Bengali emotion classification; inference cost named as a trade-off | Names the cost question without answering it |
| Hossain and Faisal Kabir (2026), IEEE Access, doi:10.1109/ACCESS.2026.3701520 | Bengali-specific tokenisers need 34-51% fewer tokens per word than multilingual ones | Supports the Bangla token-premium point |

## Notes

- Strings 1 and 2 were run with or without the suggested `AND PUBYEAR > 2019` filter; it does not affect the counts, because every String 1 hit is from 2023-2026 and String 2 returned nothing. String 3 was run with no year limit.

- An earlier run of the same themes in Scopus **Semantic Search** returned "top 100" lists
  rather than Boolean counts; those runs were kept only as a supplementary check and are not
  the basis of any count in the paper.
- The CSV exports of the String 1 and String 3 results (`AS_String1.csv`, `AS_String3.csv`) are
  held by the authors and can be added here on request.
- Web of Science and Google Scholar were not searched; the paper's novelty statement is limited
  to Scopus.
