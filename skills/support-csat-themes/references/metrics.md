# Satisfaction metrics

| Metric | Scale | Formula | Notes |
| --- | --- | --- | --- |
| CSAT | 1-5 | share of responses scoring 4 or 5 | The script reports CSAT % and the average. Negative = 1-2. |
| NPS | 0-10 | % promoters (9-10) minus % detractors (0-6) | Ranges -100 to +100. Passives (7-8) count only in the total. Negative = 0-6. |
| Star rating | 1-5 | treat as CSAT | App store ratings skew to extremes. |

## Reading the results

- **Sample size.** Under about 30 responses a week, a 10-point swing can be noise.
- **Response bias.** Unhappy customers answer surveys more often after a bad experience; compare
  like with like (same survey, same channel).
- **Negative share** per theme shows how often a theme appears in negative responses; a theme
  with few mentions but 100% negative share can still be the sharpest problem.
- **Mixed comments** can carry several themes; counts can add up to more than the number of comments.

## Benchmarks (rough)

CSAT around 75-85% is typical for e-commerce and SaaS support; NPS above 30 is good for most
consumer businesses. Your own trend matters more than any benchmark.

## Bangla comments

The theme dictionary includes common Bangla words (ডেলিভারি, দেরি, দাম, ব্যবহার, রিপ্লাই, রিফান্ড,
বিকাশ, অ্যাপ). Banglish comments ("delivery onek late") match the English words. Bangla digits in
the score column (৪, ৫) are read correctly.
