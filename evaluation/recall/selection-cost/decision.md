# Which shortcut to keep

In the [first rotation](https://github.com/nazeeh111/X-Factor/tree/05121704df45e221332bc500ac9c540d64a541e6/evaluation/recall/selection-cost), opening references reduced CPU and bytes hashed by over 50% and 90% respectively in each layout. Search saved under 10% of the bytes hashed in both. The shared layout's listing and literal controls used 11.8% more combined CPU, above the investigation threshold. The original measurement has SHA-256 `65ae37e40b92b00b05e679d71115d2a2d54026d7354fcd21ada645245a2f201f`.

Drop early scoring. Restore the original preview and scoring order. Keep only the rejection of impossible references for an explicit selection. Repeat all 400 pairs against the same baseline, including listings and searches. Use the same [thresholds](protocol.md) and record both measurements, including observed increases. Preserve the old identifiers. There is no change to the search terms, grants, scoring function or storage format.
