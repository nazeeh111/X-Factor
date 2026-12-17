# Extending a prescribed layer to a path

## Scope and witness

The conjectured unrestricted local exclusion on 112 vertices is **false**. The author of the submitted solver provided the following two Q7 masks, each in low then high 64-bit limbs.

```text
A = (10838359358483032470, 115902218922390)
B = (7608384069219805590, 7608434193246819945)
```

The graph on this Q8 set S has 112 vertices, 104 edges, eight components of 14 vertices each, and directional counts (0,0,0,16,28,28,24,8). I checked these values directly. The example therefore refutes both proposed 99- and 100-edge local exclusions at order 112 even with no small components. The prior 113-vertex target is different.

**For this particular S, an induced Q9 path with S as one whole layer of a coordinate split can have at most 91 vertices in its opposite layer.** This is an upper bound on a necessary condition. Attainability of 91 is not claimed. In particular this S cannot be one whole layer of a 219-edge path, which would need 108 opposite vertices. The same applies to a translated or coordinate-permuted image of S. Longer paths can be truncated to the relevant prefix before applying a whole-layer test.

[The independent implementation](extension.hpp) uses direct vertex labels. The projection of crossing labels and the need to omit endpoint labels originate with the counterexample's author. The implementation computes a separate opposite-size bound from connectivity and coloured incidence. [The test program](diagnostic.cpp) and [its log](../extension.log) retain the witness and controls. All nine-cube conclusions here refer to the unrestricted induced-path problem.

## Which labels can cross

Let a nonempty induced linear forest S be one layer, with T its nonempty opposite layer. Write g = |S| − edges(S) for its component count and p for the number of path endpoints in S. Every isolated vertex of S must cross and must itself be a path endpoint. A vertex of S of degree two cannot cross. A vertex of degree one crosses unless it is a global endpoint. Thus J = S ∩ T consists of all isolates and all but p minus the isolate count of the degree-one vertices. The number of crossing labels is k = 2g − p.

Enumerate zero, one or two omitted degree-one vertices and require p ≤ 2. Two omissions from one component would disconnect that component from T. Adjacent labels in J give a square. The graph is connected, so k must be positive. These conditions cover every possible attachment of the whole path to S.

## Bounding the opposite side

Use ordinary Q8 label parity for both layers. Put H = Q8 minus S. For a given J, a vertex of H with one neighbour in J is a single, one with two neighbours is a double, and one with none is free. Every other vertex is unavailable. A double whose two J neighbours belong to one component of S is also unavailable, since it would create a cycle through S.

1. A retained double has both degree slots occupied by J, leaving none for H. Mark all singles and all free vertices reachable from them within the graph on singles and free vertices. Every retained free vertex must be marked. A path from it to S must first meet a single, since a double cannot be entered from H. Degrees in this marked graph therefore bound the number of possible neighbours within H for every retained single or free vertex.
2. For each colour c, let k_c count its J labels. Let m_c count distinct such labels with at least one candidate contact of the opposite colour. Every other J label of colour c is isolated within T and consumes one of T's global endpoints. Put z_c = k_c − m_c. At most m₀ + m₁ edges in T meet J.
3. In colour c let u_c and w_c count marked free vertices of marked degree at least two and exactly one. A retained weak free vertex consumes a T endpoint. A retained single also consumes a T endpoint if its marked degree is zero. Let D_c count distinct crossing sources of singles of colour c and P_c the corresponding count using only singles of positive marked degree. Each such source can support at most one retained single. The number of T edges entirely in H is at most 2u_c + w_c + P_c, by summing incidence on that colour alone. Use the smaller sum of the two colours.
4. Try all endpoint allocations r₀ + r₁ = 2 − p in T. Reject r_c < z_c. For each integer s from zero to r_c − z_c representing the number of retained unproductive singles, colour c has at most u_c + min(w_c,r_c − z_c − s) free vertices. It can retain at most min(D_c,P_c + s) singles. Every other retained contact requires two crossing slots. Thus the number of retained contacts of colour c is at most floor((m_{1−c} + min(D_c,P_c + s))/2), also capped by the actual number of candidate contacts. Add k_c and maximize the total over s to obtain an upper bound V_c on T vertices of that colour.
5. Write h for edges(T). Bipartiteness gives the exact identity h + k_c + r_c = 2|T_c|. Consequently h ≤ 2V_c − k_c − r_c. Intersect these two upper bounds with the sum of the bounds from steps 2 and 3. Round h down to the parity of k₀ + r₀. Finally |T| = h + g + 1 − p by the degree sum in T. Maximize this upper bound over all choices of J and all endpoint allocations.

For the witness there are 129 independent crossing choices across the three possible values of p. If N denotes the H-neighbourhood of J, at least |N| − k labels must be omitted even from the crude incidence test. The table gives the smallest such lower bound and the largest upper bound on |T| over the choices for that p.

| p | k | Minimum forced H omissions | Upper bound on opposite size |
| ---: | ---: | ---: | ---: |
| 0 | 16 | 56 | 83 |
| 1 | 15 | 53 | 87 |
| 2 | 14 | 50 | 91 |

## Controls

The undefined-behaviour sanitizer run checked every labelled Q4 induced path with vertices on both sides of a fixed cut. All 2,264 survived with their actual crossing labels. The upper bound was attained on 816 of these cuts. Insisting that S contain no global endpoint loses 992 cases. All 18 labelled cuts of the supplied 191-edge witness also survived with their actual crossings.

From the review directory, the diagnostic runs independently of all generated Q7 files.

```sh
c++ -std=c++17 -O2 -fsanitize=undefined -fno-sanitize-recover=all more/diagnostic.cpp -o more/diagnostic
./more/diagnostic
```
