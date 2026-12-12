
### J001 attempt 1: B -> C
- span 1: B rejected, A kept: B invented $h$ as a risk quantity, misread 'smallest cost ... maximizing concave sum of mass entropies', dropped 'support bound', used 'we'; retried in chunks (J002)
- span 2: `all completions in this region` -> `every compatible completion in this region` : B dropped 'compatible': the claim holds only for completions compatible with the information cap (A: 'every compatible completion in the region')

### J002 attempt 1: B -> C
- span 1: B rejected, A kept: both drafts (a1,a2) changed 'act' to 'provide a service', dropped 'on the two resolved masses'/'support bound', first-person 'we'; A kept
- span 2: B rejected, A kept: a1/a2 lose 'resolved harm rate', 'smallest cost' and rectangle/simplex wording or invent 'applicable law'/'usual situation'; A kept
- span 3: `would be sufficient.` -> `can settle the decision.` : B dropped the decision-theoretic point of the bound (A: 'can settle the decision')

### J003 attempt 1: B -> C
- span 1: `If $a+c>\beta$ then from~` -> `A risk above $\beta$ requires $a+c>\beta$, and from~` : B dropped the premise 'a risk above beta': S_p(beta-a)<rho only holds for a compatible risk above beta
- span 1: `So if either $G_0$ or $G_1$ exceeds $\rho$,` -> `So if either $G_0$ or $G_1$ is at least $\rho$,` : A: 'at least rho' (the check uses >=); 'exceeds' strengthens the condition
- span 1: allowed gate differences [('math', [], ['$G_0$', '$G_1$', '$S_p$'])]
- span 2: `provided we are on the relevant event` -> `provided we are on the coverage event` : term defined in Theorem 6.1; 'relevant event' is undefined
- span 2: `does not increase the error rate` -> `does not increase the error probability` : A: 'extra error probability' (error rate could be read as the harm rate)

### J004 attempt 1: B -> C
- span 1: `Then on the event of interest, the current region is nonempty.` -> `Then on the coverage event, the running region stays nonempty.` : 'event of interest'/'current region' are undefined; A uses the coverage event of Theorem 6.1 and the running region, which stays nonempty at every look
- span 1: `Provided $U<\beta$, we will be certain to accept, via the support bound or $G_0$.` -> `If $U<\beta$, the combined rule almost surely certifies on this event by either the support bound or $G_0$.` : B turned 'almost surely certifies' into 'certain to accept' (stronger, and wrong terminology); sentence reverted to A
- span 1: `converge a.s. to the relevant probabilities` -> `converge a.s. to their true probabilities` : A: true probabilities (the target of consistency)
- span 1: `exceeds $2/\pi$` -> `is at least $2/\pi$` : A: 'at least' (non-strict bound)
- span 1: `so accepted values tend to $y$ (by compactness)` -> `so admitted probabilities approach $y$ (by compactness)` : A: 'admitted probabilities' (the set of probabilities not rejected by the region), not 'accepted values'
- span 1: `the support bound will pass.` -> `the support check eventually succeeds.` : B dropped 'eventually'; A states eventual success of the support check
- span 1: `Hence~\eqref{eq:rate} will hold a.s.,` -> `Hence~\eqref{eq:rate} will hold eventually,` : B replaced 'holds eventually' by 'a.s.', changing the mode of convergence claim

### J005 attempt 1: B -> C
- span 1: B rejected, A kept: B lost 'unresolved cases ... fully audited cohort' and 'larger endpoint cost covers the interval by convexity', rewrote 'transporting a cap' as an unrelated sentence; retried in chunks (J007)
- span 2: B rejected, A kept: B replaced every \href by a bare \url and dropped/ reworded revision links; retried with link tokens (J006)

### J006 attempt 1: B -> C
- span 1: B rejected, A kept: B: 'audited cohort' lost, 'larger endpoint cost covers the interval by convexity' became 'the maximum value will exceed all others'; A kept (chunk retried in J008)
- span 2: `qualitative judgement` -> `subject-matter judgement` : A: 'subject-matter judgment' (not qualitative)
- span 2: `rates greater than $q$ as well` -> `rates on the opposite side of $q$ as well` : A: the cap may admit rates on the opposite side of q, whichever side that is; B fixes a direction
- span 3: B rejected, A kept: B invented an alternative elicitation ('maximum allowable number of adverse outcomes'); A kept (retried in J008)
- span 4: `All program code, model parameters, and summary statistics` -> `All program code, synthetic specifications, and aggregate results` : A: synthetic specifications and aggregate results (B misdescribes the deposited material)
- span 4: `[revision \texttt{eeb5afa}]` -> `revision \texttt{eeb5afa}` : stray square brackets
- span 4: `[\texttt{ce8d86d}]` -> `revision \texttt{ce8d86d}` : stray square brackets; revision identifier needs its label
- span 4: `give the equivalent results for fixed numbers` -> `reproduce the fixed-count comparisons` : A: the scripts reproduce the fixed-count comparisons
- span 4: `Raw data are provided via Zenodo` -> `The external data are distributed separately through Zenodo` : A: the data are external to the study and distributed separately

### J007 attempt 1: B -> C
- span 1: B rejected, A kept: B opens 'An alternative is' (no antecedent), drops 'budget' and 'comparable'; A kept after two attempts (a1 in J006, a1 here)
- span 2: `acceptable values of $v$` -> `plausible values of $v$` : A: plausible rates (the elicited range), not acceptable
- span 2: allowed gate differences [('math', [], [])]
- span 3: B rejected, A kept: B turns 'transporting a cap requires comparable selection' into an instruction and drops 'used for calibration'; A kept after two attempts
- span 4: `time available` -> `deadline` : paper terminology: deadline
- span 4: `probability of any false certificates` -> `probability of ever issuing a false certificate` : A: 'ever' (time-uniform error control)
- span 5: `lower the rate of non-response` -> `reduce missingness` : paper terminology: missingness

### J008 attempt 1: B -> C
- span 1: `extends above the frontier` -> `crosses the frontier` : A: 'crosses the frontier' (range straddling it, not just exceeding)
- span 2: `will always allow the full range of interest` -> `will always allow the unrestricted interval` : A: a cap of log 2 always permits the unrestricted interval; 'full range of interest' is a different object
- span 2: `choosing the minimum allowable maximum (the retrospective replay)` -> `setting the cap at the smallest compatible value (as in the retrospective replay)` : A: the cap at the smallest compatible value; 'minimum allowable maximum' is garbled
- span 3: B rejected, A kept: B: 'Recording and analysis are separate design choices' became 'no obvious reason ... more coarsely', 'preserves the option to merge' became 'clearly beneficial', 'Theorem~' label lost before \ref, 'when recording is free' dropped; A kept (a1 earlier, a1 here)
- span 4: `With a matched control group,` -> `In the matched control,` : the matched control is a matched law, not a control group
- span 4: `see if the proposed range straddles the region of interest, and observe further` -> `check whether the budget range intersects the decision window, and reserve new observations for monitoring` : A: 'budget range', 'decision window' and 'new observations for monitoring' (defined terms of the paper)
- span 4: `given limit on information gain` -> `fixed information cap` : A: 'information cap'

### J009 attempt 1: B -> C
- span 1: `It is always desirable to record as accurate a time as possible, to leave open the possibility of combining bands.` -> `Keeping the finest available time stamp preserves the option to merge bands later.` : B turns an option-value statement into an unqualified 'always desirable' claim (recording is not always costless); sentence reverted to A
- span 2: `the minimum sample cost will not rise` -> `the optimal first-order sample cost cannot increase` : A: optimal first-order sample cost (Theorem 5.3 concerns the optimal first-order cost)
- span 3: B rejected, A kept: B conflates the two drift mechanisms, drops 'stable observed frequencies' and invents the symbol $P_0$; A kept after two attempts (whole paragraph, chunked)
- span 4: `Some assessment of the reliability of labels, the nature of any changes to the resolution procedure, and the outcome of a suitably chosen sample of unresolved cases, all determined by independent review, would be desirable.` -> `A prospective evaluation would need to establish label quality, document changes in the resolution process and follow a representative sample of open cases through independent adjudication.` : B weakens 'would need to' to 'would be desirable' and loses 'prospective evaluation'/'representative sample'; sentence reverted to A
- span 5: `An upper bound on the value of better timing can be calculated prior to selecting a sequential procedure.` -> `The value of timing is measurable before choosing a sequential algorithm.` : B changes the value of timing into an 'upper bound on the value'; sentence reverted to A
- span 5: `allows calculation of the point at which records on the finer scale will take` -> `determines exactly the point at which records on the finer scale will take` : A: the increment determines exactly when finer records move the population
- span 5: `an upper limit of about $\delta$ on the probability of certification to power 1` -> `a ceiling of $\delta$ on certification probability to attainable power one` : A: ceiling of delta (at most delta, not 'about'); attainable power one
- span 5: `In this example only 2 bands were required.` -> `Two bands achieved that separation in the strong-contrast design.` : A: names the design; B's 'example' is ambiguous
- span 6: `the minimal sample cost` -> `the optimal sample cost` : A: optimal sample cost
- span 6: `an acceptable upper bound on the parameter of interest` -> `a defensible cap` : A: the cap on information; B misidentifies it as a bound on the parameter of interest
- span 7: B rejected, A kept: B: 'Independent', 'information budget' and 'what collecting more endpoint records cannot' lost; A kept after two attempts

### J010 attempt 1: B -> C
- span 1: B rejected, A kept: B turns the question into 'is there value in recording' and drops 'harmful outcomes', 'binary', 'upper bound'; A kept after three attempts (full, half, chunk)
- span 2: B rejected, A kept: B: 'time scale ... obvious constant' misstates 'finer timing shifts the information profile by an observable constant'; A kept after three attempts
- span 3: `At or above the sharp end point, no uniformly valid procedure can certify` -> `If the sharp upper endpoint reaches the threshold, no uniformly valid procedure can ever certify` : B omits the threshold condition (endpoint reaching the threshold, not merely 'at or above the endpoint') and 'ever'
- span 3: `At values lower than this, certainty of eventual certification is possible.` -> `Below the threshold, eventual certification with probability one is possible.` : B: 'values lower than this' has no referent; A: below the threshold, probability one

### J011 attempt 1: B -> C
- span 1: `We write $\theta=P(Y=1)$.` -> `Its risk is $\theta=P(Y=1)$.` : B drops the name 'risk' for theta, used throughout
- span 1: `A time $T$ (which` -> `A resolution time $T$ (which` : A: T is the resolution time; B leaves T undefined
- span 1: allowed gate differences [('math', ['$Y=1$'], []), ('nums', [], ['1'])]
- span 2: `We set $Z=k$ if $T\in(t_{k-1},t_k]$, that is, resolved at or before time $t_k$; $Z=* \equiv T>H$.` -> `Write $Z=k$ for resolution in $(t_{k-1},t_k]$ (including time zero in the first band), and $Z=*$ for $T>H$.` : B: 'resolved at or before t_k' is cumulative, but Z=k is the band (t_{k-1},t_k]; first band includes time zero; sentence reverted to A
- span 2: allowed gate differences [('math', [], [])]
- span 3: B rejected, A kept: B: '2K+1 non-zero cells' (cells may vanish), duplicated definition of a_k,b_k, summation indices dropped; A kept
- span 4: B rejected, A kept: B: invented notation (a_1,a_2), 'true positives', 'undiscovered trues', and dropped 'without a restriction'; A kept

### J012 attempt 1: B -> C
- span 1: `If it did, we should pay towards the cost of ascertaining the result.` -> `Including it would charge the budget for the act of observing the outcome.` : B: 'pay towards the cost of ascertaining' loses that the information budget would be charged; sentence reverted to A
- span 1: `yields 
\begin{equation}` -> `gives the profile 
\begin{equation}` : A: the quantity is named the profile (used in Sections 3-5)
- span 1: `Alternatively, set` -> `Equivalently, set` : A: 'Equivalently' - same quantities, not an alternative
- span 2: `with the last term being zero. It is the usual chain rule.` -> `where a term of zero weight vanishes. This is the chain rule for mutual information.` : B: 'the last term being zero' is wrong (which term vanishes depends on weights); A states the zero-weight convention
- span 2: `as a measure of heterogeneity` -> `as a measure of observed heterogeneity` : A: observed heterogeneity (among resolved bands)
- span 2: `When $0<c<1$, this is the weighted Jensen--Shannon distance between $\text{Ber}(q)$ and $\text{Ber}(u/c)$.` -> `This is the weighted Jensen--Shannon divergence between Bernoulli laws with probabilities $q$ and $u/c$ when $0<c<1$.` : B: 'distance' is incorrect (JS distance is the square root of the divergence) and new notation Ber() introduced; sentence reverted to A
- span 2: `In the case $D=m(a,b)$ we have` -> `For the endpoint record $D=m(a,b)$, hence` : A: the endpoint record; B drops the identification
- span 2: allowed gate differences [('math', [], ['$\\tau=0$'])]
- span 3: B rejected, A kept: B: Theta described as 'values of p', 'no such p exists' for an incompatible budget, endpoints as 'value of p'; the theorem statement keeps A after one attempt (formal wording)
- J012 span 2 follow-up: 'hence $\tau=0$ so the whole profile' -> 'and' (grammar after the earlier edit)

### J013 attempt 1: B -> C
- span 1: `the second derivative is non-negative, at least for $q=0,1$.` -> `the second derivative is positive even for $q=0,1$.` : B reverses 'even for q=0,1' to 'at least', and weakens 'positive' (strict convexity needs positivity)
- span 1: `It follows that $J(cq)=0$ for these values.` -> `Substitution gives $J(cq)=0$.` : B: 'for these values' is not meant; J(cq)=0 follows by substitution
- span 1: `Hence the sublevel set is an interval, with the above end-points.` -> `The sublevel set is therefore a closed interval with the stated endpoints.` : A: closed interval (sublevel set of a continuous function on a closed domain)
- span 1: `Any point in it yields pairs of cells, non-negative and adding up to 1, giving rise to the required probabilities and satisfying the cap constraint,~\eqref{eq:profile}.` -> `Conversely each point of this interval supplies nonnegative cells $(a_k,b_k)$ and $(u,c-u)$ summing to one. This joint law gives exactly the observed probabilities and satisfies the cap by~\eqref{eq:profile}.` : B loses 'conversely' (sharpness direction), the explicit cells and the joint law; sentences reverted to A
- span 1: `Thus all possible risks are covered.` -> `Every candidate risk is attained.` : A: 'attained' (sharpness); 'covered' only gives containment
- span 2: `$S_F(u)-S_C(u)=\Delta` -> `For every $u$, $S_F(u)-S_C(u)=\Delta` : B dropped the quantifier 'for every u'
- span 2: `So for $\rho\ge\tau_F$,` -> `For $\rho\ge\tau_F$,` : not a consequence of the preceding display
- span 3: `is an average of the rates` -> `is a weighted average of the rates` : A: weighted average (weights are fine-band masses)
- span 3: `strict concavity of $h$ yields the result, multiplied through by the mass of the band.` -> `strict concavity of $h$ gives the sign and equality condition after multiplication by the band mass.` : B: 'the result' is undefined; A names the sign and equality condition
- span 3: `If $a+c$ is attained as a fine upper bound, then both upper and lower bounds for $S$ coincide at $a+c$.` -> `If the fine upper endpoint saturates, both endpoints equal $a+c$.` : B garbled: it is the two upper endpoints (fine and coarse) that equal a+c; sentence reverted to A
- span 3: `allowing more mass to be 'hidden' in the coarse band.` -> `so continuity admits a larger coarse hidden mass.` : A: continuity step; B drops it
- span 3: `No translation leaves the sets unchanged.` -> `A zero shift gives identical sets.` : B contradicts the proposition (zero shift leaves the sets unchanged); sentence reverted to A

### J014 attempt 1: B -> C
- span 1: `It all depends on what restrictions are imposed on the selection.` -> `The nesting property depends on how selection is restricted.` : B drops the subject 'nesting property' that the paragraph is about
- span 2: `yields $[.40710,.66962]$.` -> `yields $[.40710,.66962]$ after rounding.` : A: the endpoints are rounded values
- span 2: allowed gate differences [('math', [], [])]
- span 3: `Thus the various intervals nest.` -> `Here the intervals happen to nest.` : B states nesting as a consequence; in A it holds in this example only (the next example shows it can fail)
- span 3: `in both bands, both conditional` -> `in \emph{both} bands, both conditional` : A emphasises 'both' (the contrast with the first example)
- span 3: `Requiring that the odds be bounded no matter which subsets of risks appear eliminates this difficulty.` -> `An information cap avoids this dependence on which risk sets enter the odds comparison.` : B replaces the paper's remedy (an information cap) with a different, unsupported one; sentence reverted to A
- span 3: allowed gate differences [('nums', [], [])]
- span 4: `For a population certificate we also need $U\le\beta$ for some $\beta$, $0\le\beta\le1$, as well as the conditions for compatibility. So for example, no evidence can show a set to be safe.` -> `A population certificate requires compatibility and $U\le\beta$, for $0\le\beta\le1$. In particular, an empty set cannot establish safety.` : B changes the quantifier ('for some beta') and 'an empty set cannot establish safety' into 'no evidence can show a set to be safe'; sentences reverted to A

### J015 attempt 1: B -> C
- span 1: `thus takes place over budgets in` -> `occurs precisely for budgets in` : A: 'precisely' (the switch occurs exactly on this set); B weakens it to an implication
- span 2: `is $\le\beta-a<c$ iff $\rho\le S_p(\beta-a)$, with equality at the lower bound.` -> `is at most $\beta-a<c$ exactly when $\rho\le S_p(\beta-a)$, with equality at the minimum.` : B's inline inequality chain differs from A's; 'minimum' refers to the minimum of S_p
- span 2: `Intersecting this with the interval of fine certificates gives the desired range; its length can be computed as $(B_F-B_C)=\Delta$ and $(B_F-\tau_F)=J(\beta-a)$.` -> `Subtracting the coarse certifying interval from the fine one yields the intersection. Its length follows from $B_F-B_C=\Delta$ and $B_F-\tau_F=J(\beta-a)$.` : B omits that the coarse certifying interval is subtracted, and changes the displayed identities' form; sentences reverted to A
- span 3: B rejected, A kept: B: 'observable' replaces 'no gaps', 'all unobserved groups' replaces 'the missing group', digit for 'one'; A kept after two attempts (J? whole earlier, chunk here)
- span 4: `the lower bound is 0, and` -> `the floor is zero and` : A: the compatibility floor (tau) is zero; 'lower bound' is ambiguous
- span 4: `There is no problem dividing through by cells tending to 0. The result is therefore natural given the form of the optimization over all joint distributions.` -> `No division by a vanishing cell is needed. The sharpness argument explains why a general optimization over joint laws gives the same answer under these constraints.` : B replaces the sharpness explanation with 'natural given the form of the optimization'; sentences reverted to A

### J016 attempt 1: B -> C
- span 1: `an absolute error of less than $\epsilon$` -> `an absolute endpoint error of less than $\epsilon$` : A: endpoint error (the bisection finds an endpoint)
- span 1: `on each branch.` -> `on each branch in exact arithmetic.` : A: the count is for exact arithmetic
- span 1: `or of drawing from the uncertainty.` -> `or the cost of sampling uncertainty.` : B's 'drawing from the uncertainty' is meaningless; A: sampling uncertainty
- span 1: allowed gate differences [('math', ['$\\epsilon>0$'], ['$O(1)$', '$\\epsilon$'])]
- span 2: B rejected, A kept: B: 'As beta increases both endpoints move upwards', 'Equivalently', and 'what is meant by sensitive' are not in A and the shift of the whole certifying interval is lost; A kept after two attempts
- span 3: B rejected, A kept: B: 'harm rates' for 'harm rate among resolved cases', 'range' for 'frontier', 'maximum' for 'cap', digits for number words, 'nats' dropped; edits would restore most of A; kept after two attempts

### J017 attempt 2: B -> C
- span 1: `Suppose there are a large number of observed cases, none certifiable.` -> `Suppose a large number of cases have been observed and the service still cannot certify.` : B's 'none certifiable' misdescribes the situation (the service cannot certify; cases are not certifiable); A: service still cannot certify
- span 1: `assume cases are independent under some common joint distribution subject only to the cap.` -> `consider independent cases from any common joint law satisfying the cap.` : A: 'any' common joint law (the impossibility must hold uniformly); B's 'some' is an existential weakening
- span 2: `Thus $T_{\rm cert}$, the time of first certificate, is a stopping time` -> `Let $T_{\rm cert}$, the time of first certificate, be a stopping time` : a definition, not a consequence
- span 2: `Under what conditions can a valid rule satisfy $P(T_{\rm cert}<\infty)=1$?` -> `The question is when a valid rule can have power one, meaning eventual certification with probability one.` : B drops the term 'power one' used in Theorem 5.1 and states the probability without the law it refers to; A restored
- span 2: allowed gate differences [('math', ['$\\infty$'], ['$T_{\\rm cert}=\\infty$'])]
- span 3: `despite the strict inequality in defining non-certification.` -> `even though the false-certificate criterion uses strict inequality.` : A: the strict inequality is in the false-certificate criterion
- span 3: `$\mathcal N$ is therefore a compact subset of the probability simplex on all pairs.` -> `It is compact as the continuous image of a closed subset of the finite joint probability simplex.` : B drops the justification (continuous image of a closed subset of the joint simplex); A restored
- span 3: `If $p$ is admissible, then` -> `For a compatible $p$,` : paper terminology: compatible
- span 3: allowed gate differences [('math', [], ['$p\\in\\mathcal N$'])]

### J018 attempt 1: B -> C
- span 1: `If $U(p,\rho)<\beta$, any valid rule has unit power at all compatible $p$.` -> `A single valid rule has power one at every compatible $p$ with $U(p,\rho)<\beta$.` : B: 'any valid rule has unit power' is false (some valid rule attains power one, not every one); A restored
- span 2: `If the risk of a completion exceeds $\beta$, validity implies that all completions lead to the same data.` -> `For a completion with risk above $\beta$, validity gives the assertion because every completion induces the same observation sequence in distribution.` : B drops 'in distribution' and the assertion being proved
- span 2: `flip each 0 to 1, independently, with probability $\epsilon$.` -> `independently change each zero label to one with probability $\epsilon$.` : labels, not digits
- span 2: `Suppose risk is exactly $\beta$. Then` -> `At equality,` : terminology
- span 2: `the mutual information cannot increase.` -> `the information cap is preserved.` : B states a different conclusion; the point is that the cap is preserved
- span 2: `Any two realizations differ in at most $n\epsilon$ places up to time $n$, so $P_p(T_{\rm cert}\le n)\le\delta+n\epsilon$.` -> `Coupling the two sequences gives probability at most $n\epsilon$ of any change through time $n$. Thus $P_p(T_{\rm cert}\le n)\le\delta+n\epsilon$.` : B: 'differ in at most n epsilon places' is wrong (coupling gives probability of any change); A restored
- span 2: `First let $\epsilon\to0$ and then $n\to\infty$.` -> `Send $\epsilon$ to zero and then $n$ to infinity.` : B adds math symbols not in A
- span 2: `To see the reverse inequality, take` -> `For the converse, put` : A wording
- span 2: `let $\widehat p_n$ be the empirical measure, and set` -> `write $\widehat p_n$ for the empirical category frequencies and define` : A: category frequencies
- span 2: `to $\infty$ whenever a term in the numerator is positive and the denominator zero.` -> `using infinity at a positive mass divided by zero.` : B garbles the convention
- span 2: `Assume an i.i.d. model with all outcomes possible and with probability of harm $\beta$. Then the quantity of interest is finite.` -> `A full-support independent law with harm probability $\beta$ gives a finite objective.` : B: 'the quantity of interest' vague; A restored
- span 2: `By compactness there is a minimum value of the objective and $\mathcal I$ is lower semicontinuous; it is 0 iff $p\in\mathcal N$.` -> `Compactness and lower semicontinuity give a minimum and make $\mathcal I$ lower semicontinuous. It vanishes precisely on $\mathcal N$.` : B adds new math ($p\in\mathcal N$), drops $\mathcal N$ occurrences; A restored
- span 2: `Let $T$ be the first $n\ge1$ with` -> `Stop at the first $n\ge1$ satisfying` : B introduces a symbol $T$ not defined in A
- span 2: `If $w\in\mathcal N$, the probability of observing $v$ in $n$ trials is at most $\exp\{-n\mathrm{KL}(v\Vert w)\}$, that is, the ratio of the probability of $v$ to the maximum over all $q$ of the probability of $v$ under $q$. There are at most $(n+1)^d$ possibilities for $v$. Hence the probability of stopping before time $n$ is at most $\sum_v\exp\{-n\mathrm{KL}(v\Vert w)\}\le(n+1)^d\exp\{-n\mathrm{KL}(v\Vert w)\}$. Summing this over $n$ yields $\sum_{n\ge1}\delta/n(n+1)=\delta$.` -> `Under $w\in\mathcal N$, each empirical vector $v$ has probability at most $\exp\{-n\mathrm{KL}(v\Vert w)\}$, by comparing its likelihood with that under $v$. There are at most $(n+1)^d$ such vectors. Summing over them and then over $n$ gives the error bound $\sum_{n\ge1}\delta/[n(n+1)]=\delta$.` : B's rewrite of the union bound changes the displayed sum, adds an inequality, and says 'ratio of the probability of v to the maximum' instead of the likelihood comparison; A restored
- span 2: `If $p\notin\mathcal N$, then $\widehat p_n\to p$ a.s. by the strong law, and lower semicontinuity implies $\liminf_n\mathcal I(\widehat p_n)\ge\mathcal I(p)>0$ a.s. Hence the threshold grows as $\log n$.` -> `Off $\mathcal N$, the strong law and lower semicontinuity give $\liminf_n\mathcal I(\widehat p_n)\ge\mathcal I(p)>0$ almost surely. The threshold grows logarithmically.` : B changes math ($p\notin\mathcal N$, $\widehat p_n\to p$, $\log n$); A restored
- span 3: `It is important that the condition involves strict inequality.` -> `The distinction at equality matters.` : A: equality
- span 3: `If the true upper endpoint of the distribution is $\beta$, the population is safe.` -> `A known population with upper endpoint $\beta$ meets the safety requirement.` : A
- span 3: `But data generated from this population may be indistinguishable from data generated from an unsafe population.` -> `A sample from this population can be arbitrarily hard to distinguish from a population that violates it.` : B overstates (indistinguishable)
- span 4: `With nested records, and assuming the cap is satisfied at the finer level of detail, use of timing increases the achievable power from at most $\delta$ to 1 iff
\[
 U_F<\beta\le U_C .
\]
holds.` -> `For nested records and a cap valid at the finer resolution, timing moves the problem from power at most $\delta$ to attainable power one exactly when
\[
 U_F<\beta\le U_C .
\]` : B: digit for 'one', 'iff ... holds'; A phrasing
- span 4: `If $0<c<1$ and $q<\beta\le a+c$,
\[
 U_F<\beta\le U_C .
\]
is equivalent to` -> `For $0<c<1$ and $q<\beta\le a+c$, this is equivalent to` : B duplicated the display equation
- span 4: `Otherwise the power does not change.` -> `Outside this threshold range there is no switch.` : A
- span 5: B rejected, A kept: B drops 'equal-proportion lift', 'under the fine cap', 'strictly increasing branch'; invents 'defined at the top of the page'; A kept (attempt 1 of 3, retry in chunks)
- span 6: `Hence the open interval and closed interval at either end of~\eqref{eq:window} correspond to the opposite type of endpoint in Theorem~\ref{thm:frontier}.` -> `The open and closed ends in~\eqref{eq:window} correspond to the opposite endpoint types in Theorem~\ref{thm:frontier}.` : B 'open interval and closed interval at either end' garbled
- span 6: `So, given any point inside the interval, there is no gain in sample size at the endpoints.` -> `Inside the window no increase in endpoint sample size can match the power attainable with timing.` : B: 'no gain at the endpoints' changes the claim; A restored
- span 7: `If $p\notin\mathcal N$, then any rule with unit power at $p$ must satisfy` -> `Suppose $p\notin\mathcal N$. Any valid rule of power one at $p$ satisfies` : valid rule; power one
- span 7: `For~\eqref{eq:benchmark}, both sides converge to the same limit as $\delta\downarrow0$, with $p$ and the partition held fixed.` -> `For~\eqref{eq:benchmark}, the ratio of the two sides tends to one as $\delta\downarrow0$ at fixed $p$ and partition.` : B: 'both sides converge to the same limit' is false (both diverge)
- span 7: `If the partitions are nested, then $\mathcal I_F(p_F)\ge\mathcal I_C(p_C)$, and if $p_F$ has full support, equality holds iff there is a $p_C$ which minimizes $\mathcal I_C$ and which agrees with $p_F$ on the proportions in each sub-band, for each label.` -> `For nested partitions, $\mathcal I_F(p_F)\ge\mathcal I_C(p_C)$. If $p_F$ has full support, equality holds exactly when some minimizing coarse law lifts to $\mathcal N_F$ by preserving the conditional fine-band proportions of $p_F$ within each observed coarse category, separately for each label.` : B loses the lift to $\mathcal N_F$ and 'within each observed coarse category'; A restored
- span 8: B rejected, A kept: B garbles the null-law lift ('gives rise to a w with w in N') and states data processing as 'must have non-negative KL'; A kept (retry in chunks)
- span 9: `So, if the sub-band proportions are the same for both labels,` -> `In particular, if sub-band proportions agree for both labels in each coarse band,` : A: in each coarse band
- span 9: `the lift will not reveal any additional information regarding the probability of harm, and the corresponding rates will be identical.` -> `the lift adds no information about harm and the rates agree.` : A
- span 9: `However, if timing is known and $p_F$ has full support, the difference in sub-band proportions will still be apparent.` -> `With full support and informative timing, the lift retains the contrast.` : B: 'if timing is known' is not the condition
- span 9: `If all laws $w$ minimizing $\mathcal I_C$ require the whole budget to achieve risk at least $\beta$, then this will incur an extra cost, and so the rate will increase.` -> `When every minimizing coarse law needs the entire budget to reach risk at least $\beta$, this added cost rules out the lift and the rate increases strictly.` : B loses 'rules out the lift' and 'strictly'; new notation 'laws w'
- span 9: `All of these results refer to the best possible rate.` -> `These statements concern optimal first-order performance.` : A: first-order
- span 9: `The following rule is easily computed, but relies on partitions into intervals, and so the number of samples required may grow with the number of intervals.` -> `The computable rule below uses coordinate intervals, whose sampling cost can increase with the number of bands.` : A

### J019 attempt 1: B -> C
- span 1: `Choose $w\in\mathcal N$ with finite divergence.` -> `Fix $w\in\mathcal N$ with finite divergence.` : A wording
- span 1: `Conditioning on the past, each increment contributes $E_p(T_{\rm cert}\wedge n)\mathrm{KL}(p\Vert w)$ to the expected log likelihood ratio.` -> `The expected log likelihood ratio through $T_{\rm cert}\wedge n$ equals $E_p(T_{\rm cert}\wedge n)\mathrm{KL}(p\Vert w)$ by conditioning each increment on the past.` : B: 'each increment contributes E_p(T^n)KL' is wrong (the total equals that); A restored
- span 1: `to ``certificate issued by $n$'' must have divergence at most this.` -> `to the event of a certificate by $n$ can only decrease divergence.` : B: 'at most this' loses the data-processing direction; quotation marks removed
- span 1: `approach 1 under $p$ but are at most $\delta$ under $w$ (first assertion of Theorem~\ref{thm:limit}).` -> `tend to one under $p$ and to at most $\delta$ under $w$, by the first part of Theorem~\ref{thm:limit}.` : numbers as words; A phrasing
- span 1: `Passing to the limit and choosing $w$ to minimize divergence yields the desired result.` -> `Taking limits and minimizing the divergence gives the bound.` : B adds an extra $w$ mention; A
- span 1: `Since $\mathcal I(p)$ is the supremum of $\mathcal I(q)$ over $q$ near $p$, there exists such a neighborhood with $\mathcal I(q)>\mathcal I(p)-\eta$.` -> `For $0<\eta<\mathcal I(p)$, some neighborhood of $p$ has $\mathcal I>\mathcal I(p)-\eta$.` : B invents 'supremum of I(q) over q near p' (it is lower semicontinuity that gives the neighborhood); A restored
- span 2: `On the complement, the probability of the empirical frequencies` -> `Outside that neighborhood the probability of the empirical frequencies` : complement of what
- span 2: `This follows from the previous argument applied to $\mathrm{KL}(q\Vert p)$, which has a strictly positive minimum on the closed set (or any finite number greater than 0 if the minimum is infinite).` -> `This follows from the same likelihood argument and the positive minimum of $\mathrm{KL}(\cdot\Vert p)$ on the closed complement (take any finite positive lower bound if the minimum is infinite).` : B introduces the symbol $q$; A notation
- span 2: `For small enough $\delta$ the quantity on the left-hand side of~\eqref{eq:benchmark} is less than` -> `For all sufficiently small $\delta$ the threshold in~\eqref{eq:benchmark}, divided by $n$, is below` : B: 'the quantity on the left-hand side' is wrong (the left side is $n\mathcal I(\widehat p_n)$; the threshold is on the right)
- span 2: `as $\log(n+1)/n$ is decreasing. Thus, to fail to certify by $n$, the process must leave the neighborhood at time $n$.` -> `since $\log(n+1)/n$ decreases. Failure to stop by $n$ therefore requires leaving that neighborhood at $n$.` : A: 'stop'; the process stops at a certificate
- span 2: `Summing over $n\ge n_0$ gives` -> `Summing the tail gives` : B adds new math
- span 2: `Finally send $\gamma$ and $\eta$ to 0.` -> `Let $\gamma,\eta$ decrease to zero.` : number as word; A math
- span 3: B rejected, A kept: B reverses the chain-rule statement (introduces $p$, $w_F$, 'minimizer for the first term', 'any minimizer'); A kept (attempt 1 of 3, retry in smaller chunks)
- span 4: `So far the benchmark in~\eqref{eq:benchmark}) involves minimizing divergence to some element of $\mathcal N$ at each point where one looks.` -> `The benchmark in~\eqref{eq:benchmark} requires a divergence minimization over the composite null at each look.` : B has a stray parenthesis and adds $\mathcal N$ notation
- span 4: `To allow for a range of thresholds, and a range of amounts of information, one would ideally like to compute a single region containing the distribution of observables.` -> `For monitoring across several thresholds and information budgets, TrajCert constructs a single confidence region for the observable law.` : B turns the section's construction into a wish ('one would ideally like')
- span 4: `We describe how to do this and, when appropriate, obtain a simple bound for a fixed threshold in $O(K)$ time.` -> `This section shows how to reuse that region and how to decide a fixed threshold in linear time when a direct bound suffices.` : B adds $O(K)$ and 'we'; A restored
- span 5: `Suppose the relevant source populations, maximum number of cases, number of categories and method of assigning categories are all determined prior to starting to monitor.` -> `Fix the source population, horizon, partition and label protocol before monitoring.` : B: 'maximum number of cases' for horizon is narrower; A terms
- span 5: `This would be satisfied if each case were independently drawn from a common distribution with full support.` -> `Independent sampling under a fixed full law is sufficient.` : B adds 'with full support' as a requirement
- span 5: `It would be violated, for example, if the target risk varied, if there was an invalid cap, or if the order were changed to, say, date of completion.` -> `Assume a common target risk and a valid cap for that law. Sorting by completion time can change the sampling law.` : B turns an assumption into a vague violation list; A
- span 5: `Other situations may arise, such as changes in the proportion referred, correlations between members of the same group, or time-trends in the error rate.` -> `A change in referral policy, dependence within a cluster or a drifting error rate can also violate the condition.` : B loses 'violate the condition'
- span 6: `of cases of one particular type, and let` -> `of cases in one category, and let` : category
- span 6: `For any $x\in[0,1]$ consider
\begin{equation}` -> `For a candidate probability $x$ use the Jeffreys mixture likelihood ratio~\cite{howard2021}
\begin{equation}` : B moved the citation into a sentence fragment after the display
- span 6: `the Jeffreys mixture likelihood ratio~\cite{howard2021}. Set the ratio to $\infty$ if the denominator is 0.` -> `Use $0^0=1$ and assign infinity at zero likelihood.` : B drops $0^0=1$ and adds $\infty$, 0
- span 6: `Intersect over all previously monitored sequences of length up to $n$ the set of values of $x$ such that the likelihood ratio is $\le d/\delta$, where $0<\delta<1$; take the product of these sets with the unit simplex to get $\mathcal C_n$.` -> `For each coordinate intersect the intervals $M_n(x)\le d/\delta$ over monitored prefixes up to $n$, then intersect their product with the probability simplex to form $\mathcal C_n$. Here $0<\delta<1$.` : B loses 'for each coordinate' and $M_n(x)\le d/\delta$; 'take the product with the unit simplex' differs from intersecting; A restored
- span 6: `Since the negative log likelihood ratio is convex as a function of $x$ (for fixed $s$), each intersection consists of one or more intervals.` -> `Convexity of the negative log likelihood for a binomial count in $x$ gives intervals.` : B: 'one or more intervals' is wrong (a sublevel set of a convex function is one interval)
- span 6: `If the union of the regions is nonempty, but contains no point which can occur as a final sequence, this indicates a problem with the model. In this event we do not certify. For our purposes set $V_n=1$ if the region is empty.` -> `A nonempty region with no compatible completion is a model diagnostic. The exact procedure withholds certification in that case. For the purpose of bounding risk set $V_n=1$ on emptiness.` : B uses 'we' and 'final sequence'; A terms
- span 6: allowed gate differences [('math', [], [])]
- span 7: `It follows that with probability $\ge 1-\delta$ we have $\Theta(p,\rho)\subseteq\mathcal T_n(\rho)$ for all $n$ and all $\rho$ admissible for $p$.` -> `With probability at least $1-\delta$, simultaneously at all monitored times and for every budget compatible with $p$, $\Theta(p,\rho)\subseteq\mathcal T_n(\rho)$.` : 'compatible' is the term defined in the paper; 'at all monitored times'
- span 7: `So if we report a set $\overline V_n$ containing $V_n$ whenever the union of regions is non-empty, and certify only if $\overline V_n\le\beta$, then` -> `If a reported upper enclosure $\overline V_n$ dominates $V_n$ whenever the union is nonempty, a rule issuing certificates only when $\overline V_n\le\beta$ satisfies` : 'we'; A
- span 7: `holds, provided the true information is at most $\rho$.` -> `under the true information cap.` : B adds $\rho$ twice
- span 8: B rejected, A kept: B's rewrite of the Ville/union-bound argument changes each step (wrong 'expected value multiplied by next observation', drops union bound over coordinates); A kept (retry)

### J020 attempt 1: B -> C
- span 1: `Each confidence sequence yields a sensitivity curve.` -> `One confidence sequence supports a sensitivity curve.` : A: one sequence supports the whole curve
- span 1: `gives no support to the assumed state.` -> `provides no evidence for the assumption.` : terminology
- span 1: `an overall confidence set` -> `a common confidence region` : terminology
- span 1: `Since the range of each coordinate must now extend over all possible probabilities, the projected upper bound will generally be larger.` -> `A larger alphabet can widen the projected bound because the coordinate intervals have to cover more probabilities.` : B drops 'larger alphabet', the actual cause; A restored
- span 1: `This is an unavoidable cost of the method (Theorem~\ref{thm:cost}), regardless of whether one keeps track of the time elapsed.` -> `Theorem~\ref{thm:cost} shows why this is a cost of the procedure, even when timing is recorded at no additional expense.` : B's 'regardless of whether one keeps track of the time elapsed' is not the claim (timing is recorded at no cost); A restored
- span 2: `We need only consider triples $(a,b,u)$, with an upper bound on $D$.` -> `It suffices to search over triples $(a,b,u)$ while bounding $D$ from above.` : 'we'; A
- span 2: `Suppose we are considering a candidate search box $A \times B \times W$.` -> `To see this, let $A,B,W$ be intervals for these three coordinates in a search box.` : B changes the math notation
- span 2: `Form $C$ as the intersection of $1-A-B$ with the confidence interval for $c$, and assume $0 \le u \le C$. Then $X$ is an interval containing all possible values of $a+u$. If any of these is empty, the search box is rejected.` -> `Intersect $1-A-B$ with the confidence interval for $c$ to obtain $C$, using interval operations. Impose $0\le u\le c$, and let $X$ enclose the resulting $a+u$ in $[0,1]$. Empty ranges rule out the box.` : B writes $u\le C$ (wrong: u is bounded by c) and drops the enclosure of a+u in [0,1]; A restored
- span 2: `As before, each interval can be further restricted.` -> `Here and below the intervals may be tightened by necessary constraints.` : A
- span 2: `All partial derivatives of $m$ for positive arguments are positive, such as $\frac{\partial m}{\partial s} = \log(1+t/s)$, so by continuity on the boundaries.` -> `Each partial derivative of $m$ in the positive quadrant is nonnegative, for instance $\partial_s m=\log(1+t/s)$. Continuity extends monotonicity to the axes.` : B says 'positive' (they are nonnegative) and garbles the continuity step; A restored
- span 2: `The final term is an upper bound to the remaining entropy, allowing that the two events may be mutually exclusive.` -> `The last term bounds the unresolved entropy even if its two arguments cannot occur together.` : B: 'two events' is wrong, they are two arguments; A restored
- span 2: allowed gate differences [('math', [], [])]
- span 3: `Begin with a box containing all admissible triples.` -> `Start with a box covering all feasible triples.` : terminology: feasible
- span 3: `Subdivide and recurse on sub-boxes.` -> `Replace any split box by children covering it.` : A
- span 3: `Provided there are admissible triples left, the largest value of $\sup X$ over all current boxes, that is, including the currently active one, is an upper bound to all admissible risks.` -> `If the feasible set is nonempty, at any interruption the maximum of the upper risk limits $\sup X$ of all surviving boxes, including the active box, bounds every feasible risk.` : B loses 'at any interruption'; A restored
- span 3: `Any box with $\sup X$ less than or equal to a known admissible risk can be discarded, provided that risk is still being considered.` -> `Boxes dominated by a verified feasible risk may be removed if that risk remains in the maximum.` : B loses 'verified'; A restored
- span 4: `All admissible triples are initially contained. Each rejection leaves all admissible triples above some value, by~\eqref{eq:box} and the mass conditions. Subdivision maintains this. Hence the result by induction, since we wish to maximize $a+u$.` -> `Every feasible triple starts covered. Each exclusion preserves coverage of all triples above the retained feasible value, by~\eqref{eq:box} and the mass constraints. A split preserves the same property. Induction gives the claim since the objective is $a+u$.` : B: 'leaves all admissible triples above some value' loses 'retained feasible value'; A restored
- span 5: `If this lies at or below $\beta$, we have an upper bound.` -> `If this lies at or below $\beta$, the upper comparison is settled.` : 'we'; A
- span 5: `If there is a known admissible value greater than $\beta$, no certificate can exist at that look.` -> `If a verified feasible value exceeds $\beta$, no certificate can be issued at that look.` : 'verified'
- span 5: `If the box lies well clear of the highest admissible value, we may stop, retaining only the upper limit.` -> `If the gap between the box and the highest feasible value is small, the search may stop with the \emph{upper limit} retained.` : B: 'lies well clear' is the opposite of a small gap; A restored
- span 5: `We would otherwise run the risk of under-estimating the risk by the size of the gap.` -> `Discarding that limit could understate risk by the gap.` : 'we'; A
- span 5: `imposed maximum depth` -> `node limits` : A
- span 5: `In none of these cases do we necessarily control the error in maximizing.` -> `In none of these cases is the maximization error necessarily controlled.` : 'we'
- span 5: `It is easy to construct examples where $D^+$ remains quite large despite small boxes.` -> `A fixed $D^+$ can remain loose even as boxes shrink.` : B asserts examples; A
- span 5: `A slightly more conservative form of~\eqref{eq:box} is used in practice.` -> `The experiments use a conservative variant of~\eqref{eq:box}.` : B: 'in practice' vs the experiments
- span 5: `For the terminal entropy, the minimum of evaluating over the interval and the total upper mass times $\log 2$; the latter, alone, if either interval has an endpoint at zero.` -> `For the terminal entropy they use the smaller of an interval evaluation and the upper total mass times $\log 2$, using the latter alone when either interval touches zero.` : B is a sentence fragment; A restored
- span 6: `Taking $a=b=.4$` -> `For example, take $a=b=.4$` : A
- span 6: `Of course, in both cases we continue to have an upper bound.` -> `Both calculations preserve the upper-bound guarantee.` : 'we'
- span 6: allowed gate differences [('ref', [], ['\\eqref{eq:box}'])]
- span 7: `Inputs are read as binary expansions.` -> `The implemented comparison uses binary representations of the input budgets.` : A
- span 7: `Square roots are calculated, to speed finding zeros.` -> `Ordinary floating-point calculations propose roots to accelerate inversion.` : B: 'Square roots are calculated' is wrong (candidate roots of the inversion); A restored
- span 7: `using Arb to evaluate special functions and midpoints with radii, and bracketing outwards to find confidence limits.` -> `with Arb midpoint-radius arithmetic~\cite{johansson2017} for special functions and outward brackets for confidence limits.` : B drops the citation to Arb (johansson2017)
- span 7: `Thus we require correct behavior of balls` -> `The enclosure argument assumes valid ball evaluations` : 'we'; A
- span 7: `Further tests, specific to given inputs, are made in Appendix~\ref{sec:diagnostics}.` -> `Independent optimization checks in Appendix~\ref{sec:diagnostics} test its realization on particular inputs.` : A
- span 8: `After a ``successful'' computation, various checks are made, in the order shown in Figure~\ref{fig:states}.` -> `Figure~\ref{fig:states} gives the order of the scientific checks after a successful calculation.` : quotation marks removed; A
- span 8: `to the proportion of harmed in the resolved cases over` -> `to the harm rate among resolved cases over` : terminology: harm rate among resolved cases
- span 8: `Trivially 0 may always be returned.` -> `Zero is always a valid fallback.` : number as word
- span 8: `Return 0 if the denominator vanishes.` -> `Use zero for an undefined ratio.` : number as word
- span 9: `This considers only whether a better upper bound on the risk could be obtained by varying the budget.` -> `Intrinsic impossibility concerns the best upper endpoint achievable by changing the budget.` : B's 'This' has no antecedent
- span 9: `It says nothing about the actual risk.` -> `It does not assert that the true risk exceeds the threshold.` : A: states what is not claimed
- span 9: `We conclude simply that incompatibility has not been shown.` -> `Passing the compatibility check means that incompatibility was not established.` : 'we'
- span 9: `There is no requirement here that one prove existence.` -> `The implemented gate does not demand a separate existence witness.` : A
- span 9: `Assuming the premises of Theorem~\ref{thm:seq}, existence follows if simultaneous coverage occurs.` -> `Under the assumptions of Theorem~\ref{thm:seq}, the true completion supplies one on the simultaneous coverage event.` : A

### J021 attempt 1: B -> C
- span 1: `If there has been a technical failure, no counts are taken up to that point.` -> `A technical failure suspends the calculation before entry.` : B changes the effect of a technical failure; A
- span 1: `Any new observation restarts the process.` -> `New observations trigger a fresh assessment.` : B overstates (restart); A
- span 2: `These experiments investigate how well the interval procedure of Section~\ref{sec:seq} performs with running intersections.` -> `The stream experiments evaluate the interval search of Section~\ref{sec:seq} with running intersections.` : A
- span 2: `An equivalent number of direct tests makes up the other experiment.` -> `A separate fixed-count comparison isolates the direct checks.` : B: 'equivalent number of direct tests makes up the other experiment' is wrong; A restored
- span 2: `Both allow the investigation of two consequences of observing more bands. One is the fall in the maximum compatible risk for the whole population.` -> `The experiments separate two effects of recording more bands. One is the reduction in the largest compatible risk for the whole population.` : A
- span 2: `keeping constant the process determining the last observation.` -> `holding the terminal observation mechanism fixed.` : terminology: terminal observation mechanism
- span 3: `Let $Y$ be distributed as Bernoulli($\theta$).` -> `Draw $Y$ with $P(Y=1)=\theta$.` : B changes the math expression; A restored
- span 3: `Then for the 8-band cases, the probabilities of resolution are` -> `For the eight-band designs the resolved probabilities are` : number word
- span 3: `Hence $q_1-q_0$ determines the distribution of terminal outcomes and $\lambda_1-\lambda_0$ determines the slope of log-odds of harm with band.` -> `Thus $q_1-q_0$ controls terminal selection and $\lambda_1-\lambda_0$ controls the trend in the log odds of harm across resolved bands.` : B: 'distribution of terminal outcomes' misstates what q_1-q_0 controls (selection into resolution)
- span 3: `unresolveds are common to all.` -> `all partitions retain the same unresolved cases.` : A
- span 4: `Behaviour as a function of available information about the population risk of late resolution.` -> `Sensitivity to the information budget in the population with late resolution of harm.` : B's 'population risk of late resolution' is wrong; A
- span 4: `Intersections with $\rho=.05$ are the smallest possible upper risks (filled circles).` -> `The right intersections with $\rho=.05$ give the sharp upper risks (filled circles).` : B: 'smallest possible upper risks' is wrong (sharp upper risks)
- span 4: `(b) All start from the corresponding lowest value.` -> `(b) Each curve starts at its compatibility floor (square).` : A
- span 5: `Adding bands increases the upper risk profile by $.02511$ nats (a); the maximum amount of information consistent with certification rises from $.03549$ to $.06060$ (b).` -> `In panel (a), eight bands raise the profile by $.02511$ nats. In panel (b), this shifts the largest certifiable budget from $.03549$ to $.06060$.` : B drops 'eight' from panel (a)
- span 5: `Halving the length of the post-treatment period reduces this to $.05835$, below $.06$.` -> `Splitting the follow-up period in half already lowers it to $.05835$, crossing the $.06$ threshold.` : 'post-treatment' is not in the paper; A
- span 5: `Further reductions to $.05590$ and $.05524$ occur with 4 and 8 bands respectively.` -> `Four and eight bands give $.05590$ and $.05524$.` : number words
- span 5: `With 8 bands, the dependence in the data-generating process amounts to $.03977$ nats.` -> `At eight bands, the dependence in the generating law is $.03977$ nats.` : number word
- span 5: `So there are values of information for which the decision would reverse, although greater than the minimum information implied by the data.` -> `Thus some budgets that would reverse the decision are too small for the actual law, even though they exceed its observable floor.` : B loses 'too small for the actual law'
- span 6: `Extending the grid of parameters considered, and applying 6 different data-generating processes, 15 levels of information and 6 values of $\beta$, each with 3 modifications of the final look, gives 1,620 comparisons.` -> `A broader grid crossed six laws, 15 budgets and six risk thresholds with three refinements of the endpoint (Appendix~\ref{sec:diagnostics}).` : B writes digits for number words and drops the Appendix reference; also changes 'laws' to 'data-generating processes' and 'budgets' to 'levels of information' inconsistently
- span 6: `In 34 cases, a non-certified final look would have been certified.` -> `Of 1,620 comparisons, 34 changed a noncertifying endpoint decision to certification.` : A
- span 6: `In 1,218 out of these 1,620, the data generating process had sufficient dependence to satisfy the imposed maximum. There were still 26 reversals.` -> `The generating law satisfied the budget at the tested resolution in 1,218 comparisons, leaving 26 changes.` : A
- span 6: `Imposing the maximum at all 8 bands reduced this to 23, out of 1,206 comparisons.` -> `Requiring the cap to hold at all eight bands left 23 changes in 1,206 comparisons.` : number word
- span 6: `With a very high level of non-resolution ($\rho=.005$), 2 bands would certify $\beta=.03$, although the real value was $.05$.` -> `For the high-unresolvedness law at $\rho=.005$, two bands certified $\beta=.03$ despite a true risk of $.05$.` : B calls rho=.005 'a very high level of non-resolution' (rho is the information budget)
- span 6: `The imposed maximum was violated at 2 bands.` -> `The assumed cap failed at two bands.` : number word
- span 6: `No reversals were found when only independence or only terminal selection was assumed.` -> `No decision changes occurred under either independence or terminal selection alone.` : A
- span 6: `These figures relate only to the particular set of parameters examined and say nothing about the frequency of such reversals.` -> `These counts describe the chosen grid. They give no estimate of how often a change would arise in practice.` : A
- span 7: `To find an example with a substantial difference between coarse and fine upper risks we chose $\theta=.02$, $(q_1,q_0)=(.30,.20)$ and $(\lambda_1,\lambda_0)=(1.5,-.6)$.` -> `A population search for a large contrast between coarse and fine bounds yielded the example with $\theta=.02$, $(q_1,q_0)=(.30,.20)$ and $(\lambda_1,\lambda_0)=(1.5,-.6)$.` : 'we chose' removed; A
- span 7: `A comparable pair of processes with $\lambda_1=\lambda_0=0$ was then used as a control.` -> `A matched control sets both slopes to zero.` : B adds new math ($\lambda_1=\lambda_0=0$)
- span 7: `All endpoint probabilities were the same.` -> `The two laws agree on every endpoint probability.` : A
- span 7: `The upper risks at the end of observation were $.07962$ for both.` -> `At $\rho=.08$, both have endpoint upper risk $.07962$.` : B drops rho=.08
- span 7: `The strong contrast gave upper risks of $.05913$, $.04976$ and $.04720$ at 2, 4 and 8 bands.` -> `For the strong contrast the upper risks at $K=2,4,8$ are $.05913$, $.04976$ and $.04720$.` : B drops K=2,4,8
- span 7: `For the control process these remained $.07962$.` -> `For the control they remain at $.07962$.` : tense
- span 7: `Values of $\beta$ around $.09$ and $.07$ thus correspond to certifying more rapidly a risk already certifiable at the end, and to achieving certification at all.` -> `The thresholds $.09$ and $.07$ distinguish faster certification of an already attainable target from attainment of a target that endpoint data cannot certify.` : B introduces $\beta$ math; A
- span 8: `Percentage of 100 simulated sequences leading to certification, for various choices of the number of looks.` -> `Percentage of 100 simulated sequences certified by selected looks at $\rho=.08$.` : B drops rho=.08
- span 8: `The whiskers represent exact 95\% confidence limits.` -> `Whiskers are pointwise exact binomial 95\% intervals.` : A: pointwise binomial
- span 8: `(c) has a lower $\beta$ than the final upper risk, and the first look is after 10,000 observations.` -> `In (c) the threshold falls below the endpoint upper risk and the first look occurs at 10,000 observations.` : B adds math $\beta$
- span 9: `Case (c) satisfies the conditions of Corollary~\ref{cor:switch}.` -> `Panel (c) places the threshold inside the window in Corollary~\ref{cor:switch}.` : A: window
- span 9: `with probability greater than .05, no matter` -> `with probability greater than 5\%, no matter` : B changes '5%' to '.05'
- span 9: `The threshold is 1.09\% greater than the sharp upper risk with 2 bands.` -> `With two bands the threshold exceeds the sharp upper risk by 1.09 percentage points.` : B: '1.09% greater' is wrong (percentage points)
- span 9: `Of 100 simulated sequences, all were certified by 50,000 observations with 2 bands, while none was certified at the end of observation.` -> `In the simulations, two bands certified 100 streams by 50,000 and the endpoint procedure certified none.` : B: 'certified at the end of observation' replaced the endpoint procedure
- span 9: `With 4 bands 99 sequences were certified at 20,000 observations, against 8 with 2 bands.` -> `With four bands 99 sequences were certified at 20,000 observations, against eight with two bands.` : number words
- span 9: `It is clear that the appropriate number of bands will depend on the value of $\beta$ and the length of observation.` -> `The choice of resolution therefore depends on the intended threshold and monitoring horizon.` : B adds math $\beta$ and 'It is clear'
- span 10: `Figure~\ref{fig:sensitivity} shows a much smaller difference.` -> `The smaller gain in Figure~\ref{fig:sensitivity} illustrates another limit.` : A
- span 10: `The margin of the upper risk at 8 bands below $.06$ was only $.00476$.` -> `At eight bands the population margin below $.06$ was just $.00476$.` : number word
- span 10: `None of 100 sequences was certified with 1 or 8 bands up to 20,000 observations.` -> `Neither one nor eight bands certified any of the 100 streams by 20,000.` : number words
- span 10: `As expected, there is no penalty for looking repeatedly at the data.` -> `The fixed-time construction allocates error across categories but makes no adjustment for repeated looks.` : B's 'no penalty for looking repeatedly' is not what the paper claims
- span 10: `A further experiment comparing the two procedures at 24 looks showed no certifications. This indicates the penalty paid for maintaining simultaneous confidence.` -> `In a separate 24-look comparison both procedures abstained throughout. The comparison measures the cost of simultaneous coverage for these designs.` : B: 'showed no certifications' / 'indicates the penalty paid' changes the claim; A restored
