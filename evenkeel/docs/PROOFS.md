# Certifying a total saving at the lowest cost: statements and proofs

**Setting.** Requests arrive one at a time. Request t would cost c_t >= 0 the old way. An opponent fixes c_t knowing
everything so far. Then we fix a chance p_t and a guess m_t, toss a coin, and see c_t only if it shows. Let
C_n = c_1 + ... + c_n, q_t = -log(1-p_t) and Λ = log(1/α). A *floor* F_n is a number computed from what was seen.
It is *valid* if P(F_n <= C_n for all n) >= 1-α for every opponent.

## 1. One number per request describes every k-score worth using

Fix k > 0. Call W_n >= 0, W_0 = 1, computed from what was seen, a *k-score* if W_n exp(-k C_n) is a supermartingale
against every opponent. Ville's inequality turns any k-score into the valid floor (log W_n - Λ)/k.

**Theorem 1.** (a) For any m_t with k m_t <= q_t, multiplying the score by exp(k m_t) when c_t is hidden and by
(exp(k c_t) - (1-p_t) exp(k m_t))/p_t when it is shown gives a k-score, and W_n exp(-k C_n) is then a martingale.
(b) For every k-score W there are guesses for which the score in (a) is at least W on every path.

*Proof.* (a) The average factor is (1-p)e^{km} + e^{kc} - (1-p)e^{km} = e^{kc}, exactly. The shown factor is smallest at
c = 0, where it is (1-(1-p)e^{km})/p >= 0 because e^{km} <= 1/(1-p). (b) Given the past, let W be multiplied by h0 when
hidden and h1(c) when shown. Since c_t is arbitrary, (1-p)h0 + p h1(c) <= e^{kc} for every c >= 0. So h1(c) <=
(e^{kc} - (1-p)h0)/p, and h1(0) >= 0 forces h0 <= 1/(1-p). Take km = log h0 (any real number, or minus infinity). The
hidden factors agree and the shown one in (a) is at least as large. Multiply over t. ∎

**Corollary 1.** For the same k, coins and guesses, the rule beats log(1+ky) scores (Mineiro 2022) and empirical
Bernstein scores (Howard et al. 2021), strictly whenever a shown cost differs from its guess. *Proof.* Mineiro's shown
factor is e^{km}(1 + k(c-m)/p). The new one minus it is (e^{kc} - e^{km}(1+k(c-m)))/p >= 0 by convexity, with equality only at
c = m. The hidden factors are equal. Mineiro (2022, Theorem 1) shows his score is at least the Bernstein one. ∎

The gain is of relative order p, so it matters when checks are not rare. It vanishes the uncertainty as p goes to 1.

## 2. With right guesses the floor is as high as a valid floor can be

**Theorem 2.** Let all costs be 1, let the coins be independent with chance p, and let F be valid at time n.
(a) If r is a whole number and (1-p)^r > α, then F cannot exceed n - r with certainty. In the limit of large n,
P(F > n-r) <= α(1-p)^{-r}. (b) As p goes to 0 and np/Λ grows, E[(n-F)^+] >= (Λ-(1-α))/q, up to a factor tending to 1.
(c) The rule of Theorem 1 with k just below q and guesses 1 has gap exactly Λ/q on every path. The single-settlement version, which replaces
α by α/U for one public uniform U, has E[(n-F)^+] = (Λ-(1-α))/q.

*Proof.* For a set A of r requests let the costs on A be 0. What is seen is the same as before unless a coin shows on A.
So P(F > n-r and no coin shows on A) <= α. The left side is (1-p)^r if F > n-r always, which gives the first part of (a). Averaging over all A of size r,
E[1{F > n-r} Q(N)] <= α, where N is the number shown and Q(N) = C(n-N, r)/C(n, r). By the law of large numbers Q(N)
tends to (1-p)^r, which gives the rest. (b) Integrate P(n-F >= x) >= 1 - α e^{q⌈x⌉} over 0 <= x <= Λ/q. (c) Each shown and
hidden factor is e^k, so the floor is n - Λ/k. For the settlement the gap is (Λ + log U)/k, and the integral of its positive part is
(Λ-(1-α))/k. It is valid at any time chosen without knowing U: P(W e^{-kC} >= U/α) <= E[α W e^{-kC}] <= α
(Ramdas and Manole 2023). ∎

So among floors that are nearly always this high the first version cannot be improved, and on average the second cannot.
For uneven known costs the same argument shows that no floor always exceeds C - c(A) for any A whose q_t sum to less than Λ. Choosing
q_t = k c_t, that is p_t = 1 - exp(-k c_t), makes every such A cost less than Λ/k, which our floor attains up to one request.

## 3. What proof costs, and why swapping changes it

A check by *re-run* costs c_t. A check by *swap* (the old way serves instead) costs S c_t, where S is the share saved.
Write χ for this price (1 or S). With small p, the loss per unit of old cost is, to leading order,

    J(p) = χ p + Λ/(n p)              right guesses:  minimum 2 sqrt(χΛ/n)
    J(p) = χ p + s sqrt(2Λ/(n p))     guesses with relative error s, long runs:  minimum of order (χ s² Λ/n)^{1/3}

**Theorem 3 (the S-law).** To leading order, proving a given fraction of a saving S by swaps takes S times as many requests as by re-runs.
*Proof.* Put p = p'/χ. In both lines J becomes the re-run loss (χ = 1) at rate p' with n replaced by n/χ. ∎
For S = 1% this is 100 times fewer. It needs p <= 1 at the optimum.

**Theorem 4 (which check to use).** Let σ² be the variance of the old cost around its guess, and σ₁² what is left once the new
way's cost on the same request is known. When noise dominates, re-running is better if and only if σ₁²/σ² < S, and using both for
one kind of work is never better than the better one. When the guard against rare surprises dominates, swapping is always better.
*Proof.* For fixed k the loss from one request is χ p c + kσ²/(2p), minimised at σ sqrt(2χkc). Compare σ sqrt(S) with σ₁.
Used together with chances p₁, p₂ and the best weights, the precisions add: p₁/σ² + p₂/σ₁². Minimising
S p₁ + p₂ for a given precision is a linear programme with one constraint, solved at a corner. When the guard dominates, both need q >= k m, and the
swap is cheaper because S < 1. ∎

## What is ours and what is not

Known: Ville's inequality, betting and mixtures (Howard, Ramdas, Waudby-Smith and others), log(1+ky) scores for changing means (Mineiro),
sampling in proportion to size and zero-error bounds in auditing, random holdouts, the randomised Markov inequality, cube-root rates
in label-efficient prediction, and optimal holdout sizes (Haidar-Wehbe and colleagues). We have not found elsewhere: the complete class in
Theorem 1 for a coin with known odds, the two matching limits in Theorem 2, the S-law, the swap-or-re-run rule, and the planner that joins them.
The search was wide but not exhaustive. Sections 3's formulas are leading-order, not finite-sample bounds. We have no matching lower
limit for noisy guesses.

For a fixed list with no errors found, size-proportional sampling with replacement (Kaplan-Markov, Stark 2009) visits as many distinct items as our rule
(India, half the cut, 5% ceiling: 32.1 against 31.9). With false claims the classic methods are slightly ahead (experiments/RESULTS_10.md). On streams a batched classic method with our planner's bets nearly ties from 3,000 requests (experiments/RESULTS_11_12.md); ours leads on short runs and when deciding request by request.
