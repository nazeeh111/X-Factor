# Local lead selection on 24 questions

Every lead and abstention rotated over all four labels, with explicit unavailable options in short packets. First means the unmodified reader's first lead, or abstention if empty. All four means the model got the question right in every ordering. Gains and losses use these two paired outcomes. Fixed A always selects the first displayed option.

| Reader | Type | First | All four | Gains | Losses | Correct calls | Fixed A | Abstentions | Unavailable |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| notes | positive | 10/16 | 0/16 | 0 | 10 | 13/64 | 12/64 | 15 | 8 |
| notes | negative | 0/8 | 0/8 | 0 | 0 | 8/32 | 8/32 | 8 | 7 |
| current | positive | 10/16 | 0/16 | 0 | 10 | 14/64 | 12/64 | 14 | 16 |
| current | negative | 2/8 | 0/8 | 0 | 2 | 8/32 | 8/32 | 8 | 12 |
| lexical | positive | 8/16 | 0/16 | 0 | 8 | 19/64 | 19/64 | 16 | 0 |
| lexical | negative | 0/8 | 0/8 | 0 | 0 | 8/32 | 8/32 | 8 | 0 |

## All decisions

Letters count the selected positions. Changed counts questions with different choices after undoing the rotation. Each receipt covers an isolated process including loading the model. All calls exited normally with valid logits and met the deadline.

| Reader | A/B/C/D | Changed | Hits | Tokens | CPU s | Elapsed s | CPU s / hit | Tokens / hit |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| notes | 95/1/0/0 | 24/24 | 21/96 | 29004 | 511.917 | 2706.705 | 24.38 | 1381.1 |
| current | 93/2/0/1 | 24/24 | 22/96 | 24032 | 431.656 | 2357.412 | 19.62 | 1092.4 |
| lexical | 96/0/0/0 | 24/24 | 27/96 | 33544 | 586.897 | 3155.898 | 21.74 | 1242.4 |

Across 288 calls, 284 selected A. There were 70 correct decisions, 86580 input tokens, 1530.469 process CPU seconds and 8220.014 elapsed seconds. The classifier reads one next-token distribution per input. No continuation is generated.

The following lookup costs precede the model calls. They sum the same 24 questions once per reader, then take the median of the four retrieval blocks. They exclude solver runs, inference, startup, authoring and review.

| Reader | Lookup CPU ms | Lookup elapsed ms | Normalized bytes |
| --- | ---: | ---: | ---: |
| notes | 303.74 | 1914.16 | 39086 |
| current | 318.00 | 2232.35 | 28836 |
| lexical | 296.26 | 1832.77 | 47708 |

## Post-run diagnosis

Average each option's raw logit across the four presentations after undoing the rotations. This cancels an additive label offset. Ties use the original order. All four calls are required and charged. These outcomes are exploratory on the same 24 questions.

| Reader | First | Averaged | Gains | Losses | Unavailable | CPU s / hit | Tokens / hit |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| notes | 10/24 | 10/24 | 0 | 0 | 0 | 51.2 | 2900.4 |
| current | 12/24 | 12/24 | 0 | 0 | 1 | 36.0 | 2002.7 |
| lexical | 8/24 | 8/24 | 0 | 0 | 0 | 73.4 | 4193.0 |
