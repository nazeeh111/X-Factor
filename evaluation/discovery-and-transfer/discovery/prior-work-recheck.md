# A stronger applicable bound in the existing literature

The prespecified benchmark used the explicit 255-edge upper bound listed for the 9-cube. During post-trial review of the original construction paper, I found that its separate 7-cube linear-forest table implies **at most 249 edges**. The frozen 255 was an incomplete literature baseline. The timed upper-bound arguments can be correct and meet the frozen numerical target while adding no improvement over the consequences of work that was already public.

Let S induce a path of L edges in the binary 9-cube. Its intersection with a coordinate 7-face is a linear forest. Write e for the number of its edges and c for the number of its connected components, including isolated vertices. The empty intersection has c=e=0. Section D.1 reports that the maximum e in Q7 for c from 1 to 8 is respectively 50, 50, 50, 52, 51, 50, 49, 48, and is 48 through c=16. Thus 3e+c≤160 throughout this range. For c≥17 the same paper's equation (7) gives e+c≤64, hence 3e+c≤192−2c≤158. This covers every possible intersection. The exact small-dimensional table rests on the authors' computer-assisted argument in section D.2. We rely on that published result; this benchmark did not independently rerun their full classification. [Orland et al., Appendix D, 30 September 2026](https://arxiv.org/html/2607.15270v3#A4.SS1)

There are 36 ways to choose two fixed coordinate directions i,j and four assignments for each pair, giving 144 faces. Each vertex belongs to 36 such faces. Each edge belongs to 28, since both fixed directions must avoid its changing bit. As e+c counts vertices in a forest, summing 3e+c over all faces gives

    2·28L + 36(L+1) = 92L+36 ≤ 144·160 = 23040.

Therefore L≤250. Now consider L=250. Let n_i denote the number of path edges in direction i. Summed just over the four faces for a fixed pair i,j, the same expression equals

    2(L−n_i−n_j)+(L+1)=3L+1−2(n_i+n_j).

This integer is odd for even L. Its upper bound 640 therefore improves to 639 for each pair. Summing over all 36 pairs gives 92·250+36≤36·639, or 23036≤23004, a contradiction. Hence **L≤249**. No assertion of priority is made for this corollary.

The timed 250- and 254-edge proofs establish valid inequalities directly. Neither lowers this literature-derived upper bound. Keep their measured scores against the original protocol and credit their mathematical arguments accurately. Report the scientific comparison separately. For the best unrestricted upper bound supported by these specific sources, use 249; the possibility that further work implies a tighter bound remains open. No timed investigator receives credit for the post-trial derivation.
