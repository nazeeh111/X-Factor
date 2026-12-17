# Pentagons also fail at order 48

Assume the simple undirected graph of the [square argument](square.md). It is four-regular, has diameter at most three, girth at least five and exactly five duplicate endpoints per root for non-backtracking walks of length at most three.

Take a 5-cycle of centers numbered modulo five. Write $A$ for the ten distinct attachments outside the cycle (two of each center index), $B$ for the vertices at distance two from the cycle and $Z$ for those at distance three. Let $e$ count edges inside $A$, and let $m_b$ count the attachments adjacent to $b\in B$. These attachments have different indices since there are no squares. Put $q=|\{b:m_b=2\}|$.

## Counting from the two ends

There are $30-2e$ edges from $A$ to $B$, so

$$
|Z|=3+2e+\sum_{b\in B}(m_b-1).
$$

Each $z\in Z$ has to see all five indices on paths $z,b,a,i$ with $b\in B,a\in A$. Its four neighbors must supply at least one extra index beyond one per neighbor. A vertex $b$ supplies at most $m_b-1$ extras at each of at most $4-m_b$ neighbors in $Z$. Thus

$$
3+2e\ \le\ \sum_{b\in B}(m_b-1)(3-m_b)\ \le\ q.
$$

From the five centers there are 25 duplicate endpoints available in total. Within the pentagon there are already ten, two at each root. Every center reaches every attachment via the pentagon in at most three steps. Hence every edge in $A$ adds two duplicates, and paths of the form center–attachment–$b$–other attachment add $m_b(m_b-1)$ for each $b$. To $b$ itself there are $3m_b$ paths via its attachment indices or their neighbors on the pentagon. This contributes at least $\max(0,3m_b-5)$ duplicates. These collections count distinct walks. Therefore

$$
15\ \ge\ 2e+\sum_{b\in B}\big[m_b(m_b-1)+\max(0,3m_b-5)\big].
$$

In particular $15\ge 2e+3q$ forces $e=0$, and any $m_b\ge3$ would cost at least ten in addition to $3q\ge9$. There are $q=3,4$ or $5$ doubles and $30-2q$ singles in $B$, and $|Z|=3+q$.

Let $t$ count ends of edges inside $B$ at doubles, and $r$ count edges inside $Z$. The sum of indices supplied to $Z$, with repetition, gives

$$
5|Z|\le 4|Z|-2r+2q-t,\qquad t+2r\le q-3.
$$

A single of index $i$ must reach both centers $i\pm2$ via neighbors in $B$. Thus it has at most two neighbors in $Z$, and with two it needs a double neighbor in $B$. Singles therefore supply at most $30-2q+t$ incidences to $Z$, while $4|Z|-2r-2q+t$ are required. Hence $4q\le18+2r$. The cases $(q,t,r)$ are $(3,0,0),(4,0,0),(4,1,0),(5,0,1)$.

## An attachment cannot carry three doubles with both free edges going to Z

Call such doubles full. Their two indices must be at distance two on the pentagon. Otherwise even both indices and their neighbors miss a center that a full double must reach. In particular the graph on attachments with one edge for each full double is simple (no square) and triangle-free (the allowed index pairs form a 5-cycle).

An attachment of index $i$ that carries three full doubles cannot reach **all four** attachments of indices $i\pm2$ in three steps. A route through its center needs at least four edges. Through a full double it can reach only that double's other attachment among the four, since $A$ is independent and $Z$ has no attachment neighbors. This gives at most three.

Two full doubles whose pairs of $Z$ neighbors are disjoint with no edge between the pairs must share an attachment. Indeed a path of length at most three must begin and end through attachments or through $Z$, and the only available connection is a common attachment. Thus three full doubles with pairwise separated neighbor sets are impossible. Their three attachment edges would pairwise intersect, so in a simple triangle-free graph they would all meet at one attachment.

## The last four cases

If $q=3$, all six vertices of $Z$ need a double and exactly six double incidences are available. These are three separated pairs. For $q=4,t=1$ there is one incidence from the double with an edge inside $B$ and six from the three full doubles. Again they are separated. For $q=4,t=0$ there are eight incidences on seven vertices. Discard one of the two doubles meeting the vertex with a repeated incidence. The other three pairs are separated.

If $q=5$, the endpoints of the unique edge in $Z$ each need at least two double incidences and the other six vertices need at least one each. All ten are used. No double meets both endpoints, by triangle-freeness. Thus four doubles meet the endpoints and the fifth is separated from each of those four. Each of those four shares one of the fifth's two attachments, so some attachment carries at least three full doubles. This was impossible.

Consequently a graph of order 48 in this model must have girth at least six. This leaves its existence undecided.
