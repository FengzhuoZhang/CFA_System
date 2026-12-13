# Question-bank website audit

The six proofread LaTeX question banks contain **630 questions** in **29 learning modules** with **101 vignette headings**. The website data represents every `Question N` heading in source order, preserves the module boundaries and shared vignette context, and includes every source prompt and solution. All **183** source LaTeX tables are present in the generated HTML when shared context is counted once.

| Bank | Questions | Modules | Vignettes | Automatically graded MC | Tables |
| --- | ---: | ---: | ---: | ---: | ---: |
| Core 1 | 92 | 5 | 17 | 58 | 58 |
| Core 2 | 99 | 6 | 17 | 71 | 35 |
| Core 3 | 82 | 3 | 10 | 52 | 16 |
| Core 4 | 82 | 3 | 16 | 52 | 22 |
| Core 5 | 108 | 4 | 10 | 108 | 10 |
| Pathway | 167 | 8 | 31 | 142 | 42 |
| **Total** | **630** | **29** | **101** | **483** | **183** |

Every one of the **483** graded multiple-choice questions has three distinct, nonempty choices. The saved correct key is one of those choices and matches the corresponding source solution’s explicit answer statement. The remaining **147** questions are written-response items without an automatic grade. The checker normalizes three split-word OCR variants in Core 5 solutions before comparing the source key.

I inspected the dense Core 4 opening option-premium exhibit in the generated vignette HTML: values `9.45`, `1.67`, `93.93`, `28.49`, `74.98`, and `9.73` all survive conversion. I also checked the six Core 5 questions whose A/B/C choices are table rows; their Yes/No combinations are exposed as distinct selectable options, with explicit source-backed keys.

Run the independent audit after rebuilding question data:

```sh
python3 website/qa_questions.py
```
