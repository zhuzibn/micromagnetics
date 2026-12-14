# MuMax3 torque signs in Eqs. (2) and (28)

This is a typeset transcription of `eq2eq28.jpg`. The photograph compares the two MuMax3 torque kernels with [Vansteenkiste et al., *The design and verification of MuMax3* (2014)](https://doi.org/10.1063/1.4899186), Sections III A and III H. The first section follows the handwriting. The second translates it into the [LLGS convention used in this project](../README.md#llgs-equation-with-dlt-and-flt).

## Transcription of the handwritten note

### Slonczewski torque — Eq. (28)

The note labels the first calculation `3/cuda/slonczewski2.cu`. With $\mathbf m$ the unit magnetization and $\mathbf p$ the unit polarization, its scalar factors and vectors are

$$
\begin{aligned}
\texttt{mxpxmFac} &= \frac{\beta\epsilon+\alpha\beta\epsilon'}{1+\alpha^2},\\
\texttt{pxmFac} &= \frac{\beta\epsilon'-\alpha\beta\epsilon}{1+\alpha^2},\\
\texttt{pxm} &= \mathbf p\times\mathbf m,\\
\texttt{mxpxm} &= \mathbf m\times(\mathbf p\times\mathbf m).
\end{aligned}
$$

The two contributions add as follows.

```text
mxpxmFac * mxpxm + pxmFac * pxm
```

$$
\begin{aligned}
\mathbf T_{\rm SL}
={}&\frac{\beta\epsilon+\alpha\beta\epsilon'}{1+\alpha^2}
  \mathbf m\times(\mathbf p\times\mathbf m)\\
&+\frac{\beta\epsilon'-\alpha\beta\epsilon}{1+\alpha^2}
  \mathbf p\times\mathbf m.
\end{aligned}
$$

The note introduces $A=\beta\epsilon$ and $B=\beta\epsilon'$. Its final expression is

$$
\boxed{
\mathbf T_{\rm SL}
=\frac{A+\alpha B}{1+\alpha^2}\,\mathbf m\times(\mathbf p\times\mathbf m)
+\frac{B-\alpha A}{1+\alpha^2}\,\mathbf p\times\mathbf m
}
$$

The handwritten margin identifies this result with Eq. (10) of reference 1 and with reference 2 below.

### Landau–Lifshitz field torque — Eq. (2)

The lower part of the photograph labels the field calculation `3/cuda/lltorque2.cu` and writes

$$
\mathbf T_{\rm LL}=-\frac{1}{1+\alpha^2}
\left[\mathbf m\times\mathbf H+
\alpha\mathbf m\times(\mathbf m\times\mathbf H)\right].
$$

The note identifies this expression with Eq. (9) of reference 1 and with reference 2.

### References written on the photograph

1. `2014-Sign issue in Sloncewski spin torque.pdf` (filename as given in the PDF annotation).
2. `summary-equations_plot.pptx`.

The equation numbers (9) and (10) are the handwritten cross-references. The two files were not independently checked. The line beside reference 2 appears to read $\epsilon=a_\parallel$ and $\epsilon'=a_\perp$. The separate sticky note on Eq. (28) of the annotated paper (PDF page 12) instead gives $\beta\epsilon=a_\parallel$ and $\beta\epsilon'=a_\perp$. The factors above retain $\beta$ explicitly so the normalization is unambiguous.

## Interpretation in the project convention

### Units and the sign in Eq. (2)

The $\mathbf T$ expressions above represent contributions to MuMax3's `torque`, which is $\dot{\mathbf m}/\gamma$ in tesla. The photograph uses $\mathbf H$ as its field symbol. In the [project equation](../../../spintronic_methods/sections/llg_equation.tex) this field is $\mathbf B_{\rm eff}$ in tesla. Convert an input field strength in A/m using $\mathbf B=\mu_0\mathbf H$.

The paper prints Eq. (2) with a leading $+\gamma_{\rm LL}$ (PDF page 5). With the project's **positive** `GammaLL`, the minus sign in the handwritten field torque gives the precession term $-\gamma\,\mathbf m\times\mathbf B_{\rm eff}$. Multiply both torque contributions by $\gamma$ once to obtain the rate in s$^{-1}$.

### Why Eq. (28) needs a plus sign

Write $\mathbf v=\mathbf p\times\mathbf m$ and $\mathbf u=\mathbf m\times\mathbf v$. For $|\mathbf m|=1$, $\mathbf m\times\mathbf u=-\mathbf v$. The Gilbert spin torque before resolving the damping term is $\mathbf T_0=A\mathbf u+B\mathbf v$. Solving $\mathbf T_{\rm SL}-\alpha\mathbf m\times\mathbf T_{\rm SL}=\mathbf T_0$ gives

$$
\begin{aligned}
(1+\alpha^2)\mathbf T_{\rm SL}
&=\mathbf T_0+\alpha\,\mathbf m\times\mathbf T_0\\
&=A\mathbf u+B\mathbf v+\alpha(-A\mathbf v+B\mathbf u)\\
&=(A+\alpha B)\mathbf u+(B-\alpha A)\mathbf v.
\end{aligned}
$$

Thus the first numerator is $\beta(\epsilon+\alpha\epsilon')$. The printed Eq. (28) has $\beta(\epsilon-\alpha\epsilon')$. The second term agrees once the order of the cross product is accounted for, since $\mathbf p\times\mathbf m=-\mathbf m\times\mathbf p$.

The [MuMax3 3.12 single-cell check](sot-pma-dmi-specification.md#native-slonczewski-mapping) distinguishes the two signs. For $\mathbf m=+\hat z$, $\mathbf p=+\hat y$, $\alpha=0.01$, $\epsilon=0.5$, $\epsilon'=0.1$ and $J_z=-4.5\times10^{11}$ A/m², the measured $y$ component was $-0.12364921$ T. The plus sign gives this value. The printed minus sign gives $-0.12315560$ T. Setting $\epsilon'=0$ removes the difference.

### Mapping to damping-like and field-like SOT

Denote the paper's $\beta$ by $\beta_{\rm SL}$ to distinguish it from the dimensionless SOT ratio $\beta_{\rm SOT}$. Equations (29) and (30) give

$$
\beta_{\rm SL}=\frac{\hbar J_z}{e M_s t_F},
\qquad
\epsilon=\frac{P\Lambda^2}
{(\Lambda^2+1)+(\Lambda^2-1)(\mathbf m\cdot\mathbf p)}.
$$

Here $e>0$ is the elementary charge. The scalar $B$ in the handwritten note is distinct from the vector field $\mathbf B_{\rm eff}$. With $\mathbf p=\boldsymbol\sigma$, the project writes the field-like term using $\mathbf m\times\boldsymbol\sigma$, reversing the order in `pxm`. Consequently

$$
\tau_D=A=\beta_{\rm SL}\epsilon,\qquad
\tau_F=-B=-\beta_{\rm SL}\epsilon'.
$$

For `Lambda=1` and `Pol=1`, $\epsilon=1/2$. For nonzero $\tau_D$,

$$
\beta_{\rm SOT}=\frac{\tau_F}{\tau_D}
=-\frac{\epsilon'}{\epsilon}=-2\epsilon'.
$$

For example, a signed ratio of $+0.20$ would require `EpsilonPrime=-0.10` in this convention. The [DC input](../sot_pma_dmi.mx3) uses `EpsilonPrime=0`. Its $\alpha\tau_D$ contribution comes from Gilbert damping.
