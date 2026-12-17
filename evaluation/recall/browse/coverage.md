# Availability of historical evidence at a fixed reading budget

Across 265 positive and 71 empty requests there are 404 required records. The columns headed 3 and 8 count positive requests with every target inside that many records. The three token columns impose a per-query limit on complete lines instead.

The last three columns use 512 tokens. They count individual target references available, correct abstentions and all supplied evidence tokens across the bank. Each cell gives the original shuffle and its reversal. Reversing document order can change ties. These runs measure availability before any model selects sources.

| Ranker | First | 3 | 8 | 256 tokens | 512 tokens | 1024 tokens | References | Empty | Tokens |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| browse | 198 / 189 | 198 / 198 | 249 / 248 | 173 / 176 | 221 / 223 | 258 / 256 | 348 / 348 | 0 / 0 | 155165 / 155019 |
| without pairs | 187 / 177 | 184 / 188 | 249 / 244 | 161 / 165 | 214 / 212 | 257 / 257 | 338 / 336 | 0 / 0 | 155028 / 155362 |
| title only | 47 / 52 | 83 / 77 | 189 / 192 | 59 / 58 | 138 / 138 | 229 / 229 | 231 / 239 | 0 / 0 | 153373 / 156785 |
| equal terms | 153 / 150 | 163 / 166 | 244 / 244 | 146 / 147 | 210 / 203 | 258 / 257 | 328 / 321 | 0 / 0 | 155046 / 156106 |
| dci | 117 / 128 | 146 / 148 | 235 / 234 | 123 / 119 | 192 / 184 | 244 / 250 | 304 / 300 | 0 / 0 | 155824 / 157459 |
| somem | 169 / 168 | 168 / 169 | 246 / 245 | 151 / 151 | 208 / 208 | 253 / 253 | 336 / 336 | 0 / 0 | 156460 / 156454 |
| automem | 117 / 128 | 146 / 148 | 235 / 234 | 123 / 119 | 192 / 184 | 244 / 250 | 304 / 300 | 0 / 0 | 155824 / 157459 |
| somem_plain | 168 / 167 | 169 / 170 | 245 / 244 | 151 / 151 | 208 / 208 | 255 / 255 | 335 / 335 | 0 / 0 | 156470 / 156464 |

## Ordering costs with the records already available

Lookup totals include both document orders and every miss. The source files were read before the local ranking timer. The upstream timers include the selected methods’ own search and rendering. Their setup includes index construction where applicable. The independent CLI costs below include starting Python and validating live evidence.

| Ranker | Lookups | Setup CPU s | Query CPU s | Query elapsed s |
| --- | --- | --- | --- | --- |
| browse | 672 | — | 2.5018 | 8.3246 |
| without pairs | 672 | — | 2.1754 | 7.1768 |
| title only | 672 | — | 2.0767 | 6.4183 |
| equal terms | 672 | — | 2.1821 | 6.3458 |
| dci | 672 | 0.0281 | 64.1834 | 220.7242 |
| somem | 672 | 0.0285 | 6.5906 | 24.5537 |
| automem | 672 | 0.0315 | 64.8599 | 249.8116 |
| somem_plain | 672 | 0.0251 | 4.1620 | 16.4284 |

## Actual command costs and coverage

The live command uses directory and attempt order to break ties and displays eight records at a time for a search. Bytes cover the actual first pages, including the headings and identifiers. CPU figures in seconds include process startup. Setup includes writing all the histories. Listing every page without a query and resolving every record in batches of up to three are separate controls.

| Bank | Records | Queries | 3 | 8 | Query bytes | Query CPU | Setup CPU | List CPU | Resolve CPU |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| confirmation | 40 | 52 | 33 | 43 | 134125 | 12.23 | 22.22 | 0.48 | 3.09 |
| transfer | 44 | 64 | 54 | 56 | 200929 | 15.99 | 29.82 | 0.47 | 3.61 |
| continuity | 60 | 100 | 63 | 74 | 333156 | 25.06 | 41.59 | 0.76 | 5.06 |
| continuation | 96 | 120 | 48 | 75 | 373373 | 34.33 | 56.24 | 1.09 | 8.80 |

## Confirmation

| Ranker | First | 3 | 8 | 256 tokens | 512 tokens | 1024 tokens | References | Empty | Tokens |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| browse | 28 / 28 | 33 / 34 | 43 / 43 | 29 / 29 | 35 / 35 | 44 / 44 | 45 / 44 | 0 / 0 | 23553 / 23744 |
| without pairs | 26 / 26 | 31 / 31 | 43 / 43 | 26 / 27 | 33 / 32 | 44 / 44 | 43 / 41 | 0 / 0 | 23744 / 24046 |
| title only | 8 / 9 | 15 / 16 | 37 / 39 | 12 / 13 | 20 / 24 | 43 / 44 | 28 / 36 | 0 / 0 | 22009 / 23997 |
| equal terms | 25 / 29 | 31 / 31 | 41 / 42 | 28 / 28 | 32 / 32 | 44 / 44 | 43 / 41 | 0 / 0 | 23597 / 24205 |
| dci | 22 / 25 | 32 / 32 | 43 / 43 | 24 / 25 | 34 / 34 | 44 / 44 | 45 / 43 | 0 / 0 | 23735 / 24510 |
| somem | 32 / 32 | 33 / 33 | 44 / 44 | 30 / 30 | 39 / 39 | 44 / 44 | 51 / 51 | 0 / 0 | 24113 / 24113 |
| automem | 22 / 25 | 32 / 32 | 43 / 43 | 24 / 25 | 34 / 34 | 44 / 44 | 45 / 43 | 0 / 0 | 23735 / 24510 |
| somem_plain | 32 / 32 | 33 / 33 | 44 / 44 | 30 / 30 | 39 / 39 | 44 / 44 | 51 / 51 | 0 / 0 | 24066 / 24066 |

## Transfer

| Ranker | First | 3 | 8 | 256 tokens | 512 tokens | 1024 tokens | References | Empty | Tokens |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| browse | 53 / 50 | 53 / 52 | 56 / 56 | 50 / 48 | 55 / 55 | 56 / 56 | 75 / 76 | 0 / 0 | 29434 / 29422 |
| without pairs | 53 / 47 | 52 / 52 | 56 / 56 | 49 / 45 | 55 / 55 | 56 / 56 | 75 / 76 | 0 / 0 | 29445 / 29458 |
| title only | 8 / 6 | 18 / 16 | 44 / 44 | 11 / 11 | 31 / 27 | 48 / 52 | 46 / 40 | 0 / 0 | 29415 / 29628 |
| equal terms | 51 / 40 | 49 / 46 | 56 / 56 | 45 / 41 | 54 / 53 | 56 / 56 | 73 / 73 | 0 / 0 | 29503 / 29726 |
| dci | 32 / 33 | 42 / 43 | 56 / 55 | 36 / 34 | 50 / 50 | 56 / 56 | 68 / 70 | 0 / 0 | 29683 / 29955 |
| somem | 40 / 40 | 48 / 48 | 55 / 55 | 40 / 39 | 51 / 51 | 56 / 56 | 72 / 72 | 0 / 0 | 29645 / 29639 |
| automem | 32 / 33 | 42 / 43 | 56 / 55 | 36 / 34 | 50 / 50 | 56 / 56 | 68 / 70 | 0 / 0 | 29683 / 29955 |
| somem_plain | 40 / 40 | 48 / 48 | 55 / 55 | 40 / 39 | 51 / 51 | 56 / 56 | 72 / 72 | 0 / 0 | 29652 / 29646 |

## Continuity

| Ranker | First | 3 | 8 | 256 tokens | 512 tokens | 1024 tokens | References | Empty | Tokens |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| browse | 59 / 58 | 66 / 64 | 74 / 74 | 55 / 56 | 71 / 71 | 75 / 75 | 106 / 106 | 0 / 0 | 45884 / 46361 |
| without pairs | 52 / 57 | 57 / 58 | 75 / 75 | 48 / 49 | 69 / 68 | 75 / 75 | 103 / 102 | 0 / 0 | 46305 / 46332 |
| title only | 11 / 16 | 20 / 24 | 45 / 50 | 14 / 18 | 31 / 34 | 63 / 59 | 52 / 58 | 0 / 0 | 45520 / 46709 |
| equal terms | 32 / 40 | 47 / 49 | 73 / 73 | 39 / 43 | 61 / 60 | 75 / 75 | 92 / 92 | 0 / 0 | 46165 / 45888 |
| dci | 25 / 24 | 36 / 36 | 67 / 66 | 30 / 29 | 47 / 44 | 71 / 73 | 73 / 72 | 0 / 0 | 46425 / 46447 |
| somem | 45 / 44 | 45 / 46 | 72 / 71 | 41 / 42 | 55 / 55 | 73 / 73 | 87 / 87 | 0 / 0 | 46579 / 46579 |
| automem | 25 / 24 | 36 / 36 | 67 / 66 | 30 / 29 | 47 / 44 | 71 / 73 | 73 / 72 | 0 / 0 | 46425 / 46447 |
| somem_plain | 45 / 44 | 46 / 47 | 73 / 72 | 42 / 43 | 57 / 57 | 74 / 74 | 90 / 90 | 0 / 0 | 46500 / 46500 |

## Continuation

| Ranker | First | 3 | 8 | 256 tokens | 512 tokens | 1024 tokens | References | Empty | Tokens |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| browse | 58 / 53 | 46 / 48 | 76 / 75 | 39 / 43 | 60 / 62 | 83 / 81 | 122 / 122 | 0 / 0 | 56294 / 55492 |
| without pairs | 56 / 47 | 44 / 47 | 75 / 70 | 38 / 44 | 57 / 57 | 82 / 82 | 117 / 117 | 0 / 0 | 55534 / 55526 |
| title only | 20 / 21 | 30 / 21 | 63 / 59 | 22 / 16 | 56 / 53 | 75 / 74 | 105 / 105 | 0 / 0 | 56429 / 56451 |
| equal terms | 45 / 41 | 36 / 40 | 74 / 73 | 34 / 35 | 63 / 58 | 83 / 82 | 120 / 115 | 0 / 0 | 55781 / 56287 |
| dci | 38 / 46 | 36 / 37 | 69 / 70 | 33 / 31 | 61 / 56 | 73 / 77 | 118 / 115 | 0 / 0 | 55981 / 56547 |
| somem | 52 / 52 | 42 / 42 | 75 / 75 | 40 / 40 | 63 / 63 | 80 / 80 | 126 / 126 | 0 / 0 | 56123 / 56123 |
| automem | 38 / 46 | 36 / 37 | 69 / 70 | 33 / 31 | 61 / 56 | 73 / 77 | 118 / 115 | 0 / 0 | 55981 / 56547 |
| somem_plain | 51 / 51 | 42 / 42 | 73 / 73 | 39 / 39 | 61 / 61 | 81 / 81 | 122 / 122 | 0 / 0 | 56252 / 56252 |
