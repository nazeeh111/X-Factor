# How many levels are needed close to the bath?

A consequence of the [contrast argument and inverse construction](construction.md) is a two-sided bound for **prescribed** preparations. Let $0<h<c<1$ and $0\le g<1$. Write $N$ for the minimum number of distinct thermal levels for which all triplet residuals are strictly positive and $G>g$. Here we impose no uniform margin on the residuals and no cap on the span or rates.

Set
$$
\rho=\frac{1-h}{(1-c)(1-g)},\qquad Y=\frac{\log(\rho c/h)}{c-h},\qquad
W=(1-h/c)\exp(-hY),\qquad K=1+\frac{\rho-1}{W}.
$$

**Bound.** Every admissible example needs $n>2K$. Every integer $n>3K$ works. In particular

$$
\lfloor 2K\rfloor+1\le N\le\lfloor3K\rfloor+1.
$$

## Necessity

Orient the centered slow mode so that all its coordinates in the contrast basis are positive. Thus $-Z(t)b(t)$ is a positive linear combination of functions
$$
H_{xy}(t)=e^{(1-t)y}-e^{(1-t)x},\qquad x<y,
$$
where $x,y$ range over energies of two levels. Indeed the coefficient of each earlier level in $u_i$ is one, the balancing negative coefficient is at level $i$, and the terms have factors $q_a>0$. Each function is positive at both preparations.

If $|b(h)|<(1-g)|b(c)|$, at least one pair satisfies
$$
\frac{H_{xy}(h)}{H_{xy}(c)}<(1-g)\frac{Z(h)}{Z(c)}.
$$
Write $m_0=(x+y)/2$ and $d_0=(y-x)/2$. The left side exceeds $e^{(c-h)m_0}(1-h)/(1-c)$, since $\sinh(s)/s$ is strictly increasing for $s>0$. Consequently
$$
\sum_i\left(e^{-h(x_i-m_0)}-\rho e^{-c(x_i-m_0)}\right)>0.
$$
The selected pair contributes $2\cosh(hd_0)-2\rho\cosh(cd_0)\le -2(\rho-1)$. Every other contribution is at most $W$, the maximum of $e^{-hy}-\rho e^{-cy}$ on the real line. Differentiation places the unique maximum at $Y>0$. Hence $(n-2)W>2(\rho-1)$.

## Sufficiency

Take $n>3K$ fixed. For small $\epsilon>0$ choose $x_2=\epsilon^2$, $x_3=\epsilon$, and $x_j=Y+(j-4)\epsilon$ for $4\le j\le n$. Use the same inverse construction with
$$
a=1/3,\quad b_*=4\epsilon^2/3,\quad E=1+\epsilon^2,\quad F=1+2\epsilon^2.
$$

In the limit, $v\to-2/3$, $\lambda-U\to2$, $d_{12}\to1/5$ and $d_{13}\to5/4$. This follows by cancelling $\epsilon^2$ in the expression for $\lambda$. Thus the conductances are positive and the contrast coordinates are strictly positive for small $\epsilon$. Triplet $1,2,3$ has both signs positive at the limit. For $1,2,j$ with $j\ge4$, the low residual is positive, and the high residual divided by $\epsilon^2$ tends to $1/5+e^{-Y}/2>0$. For $1,3,j$ and $2,3,j$ the first term of the high residual is positive for small $\epsilon$, as is the low residual. When the middle index is at least four the previous high-branch bound applies. The mode is therefore the simple slow mode.

Subtract the zero bath numerator from the numerator of $b(t)$. The terms from level two and the upper levels are $O(\epsilon^2)$ for fixed $n$. At level three the difference is $-(1-t)\epsilon/3+O(\epsilon^2)$. Therefore
$$
\lim_{\epsilon\downarrow0}\frac{|b(t)|}{\epsilon}
=\frac{1-t}{3(3+(n-3)e^{-tY})}.
$$
In this limit the desired strict ratio is equivalent to $(n-3)W>3(\rho-1)$. It holds with slack, so it persists at positive $\epsilon$ with distinct energies and positive margin. The construction can have a very small absolute signal. The assertion concerns the ratio.

## Approaching the bath

For fixed $0<\eta<1$ and fixed $g$, take $h=1-\delta$, $c=1-\eta\delta$. Then $\rho=1/(\eta(1-g))$ is constant, $Y=\log(\rho)/((1-\eta)\delta)+1+O(\delta)$, and $1-h/c$ is asymptotic to $(1-\eta)\delta$. The bounds on $N$ give
$$
N=\Theta_{\eta,g}\left(\delta^{-1}\exp\left[\frac{\log(1/(\eta(1-g)))}{(1-\eta)\delta}\right]\right).
$$

This does not give the optimal constant, the exact least number of levels at general temperatures or a fixed positive lower bound for every triplet margin. It places no restriction on a different mechanism in a model with another sign condition.
