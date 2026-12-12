
### main-013+main-014 (attempt 1) B->C edits
- `Obviously the bound must` -> `The bound must` : unsupported rhetorical 'Obviously' removed
- `would allow arbitrary uncertainty about the time` -> `would leave timing unrestricted` : meaning: orig 'would leave timing unrestricted'
- ` There are various models` -> `

There are various models` : restore paragraph break (A has 2 paragraphs; B merged)
- `could increase the maximum possible risk, given the available records` -> `changes the maximum possible risk, given the incomplete records` : statistical meaning: orig 'changes the worst risk compatible with its incomplete records'; B said 'could increase' and 'available'

### introduction-004+introduction-005 (attempt 2) B->C edits
- `a level un-certifiable under the coarser record` -> `a threshold uncertifiable under the coarser record` : terminology: 'threshold' (A) not 'level'; 'uncertifiable' unhyphenated
- `So if the upper bound to compatible risks equals the threshold, no valid rule will certify with positive probability, no matter how large the sample.` -> `If the upper bound to compatible risks reaches the threshold, every valid rule has probability at most $\delta$ of ever certifying, no matter how large the sample.` : scientific: B claims zero certification probability at equality; A/Theorem: probability at most delta. 'equals'->'reaches' (A); removed connective 'So'

### introduction-012 (attempt 1) B->C edits
- `All of the rules are shown to have upper and lower bounds in Section~\ref{sec:limits}.` -> `The limits for all rules are established in Section~\ref{sec:limits}.` : scientific: B says all rules have 'upper and lower bounds'; A: section establishes limits on what any rule can achieve
- `Methods to project the interval, as well as check its accuracy directly, are described` -> `Methods for the projection and direct checks are described` : scientific: A 'projection and direct checks'; B says methods 'check its accuracy'

### related_work-002+related_work-004 (attempt 1) B->C edits
- `How informative is the length of observation?` -> `What does an observation time reveal about missing labels?` : A: question about missing labels (lost in B)
- `What kind of error rate applies, given` -> `What error is controlled, given` : A: error controlled under repeated examination
- `assumptions on regressors and identification` -> `assumptions on regression and identification` : A: 'regression and identification conditions'
- `An open file, by definition, has no closing band.` -> `In particular, an unresolved file has no measured closing band to serve as an auxiliary predictor.` : restored omitted reason (no auxiliary predictor) and 'unresolved'/'measured'

### identification-011 (attempt 1) B->C edits
- `As before, each coarse band` -> `Each coarse band` : invented 'As before'
- `As before, the numerical cap applies` -> `The numerical cap applies` : invented 'As before'
- `for the induced observables. Obviously any` -> `for the induced observable laws. Any` : terminology (laws) + unsupported 'Obviously' removed
- `continue to apply, with equality, when` -> `remain sharp when` : A: 'coarse bound remains sharp'; B 'continue to apply, with equality' not same claim

### limits-012 (attempt 1) B->C edits
- `A change-of-measure is at the heart of most results on power-one tests` -> `The underlying change-of-measure argument is standard in the theory of power-one tests` : A: 'standard' not 'at the heart of most results' (stronger claim)
- `under what circumstances refinement increases the information rate` -> `when refinement changes its information rate` : A: 'changes its information rate' (Theorem: never reduces; equality criterion)

### results-005 (attempt 1) B->C edits
- `plots the effect of different assumptions about time of recording on the information cost of various proposed risks, and so on the resulting bound.` -> `shows how recording timing changes the cost in information of various proposed risks, and so the bound at each budget.` : A: 'shows how recording timing changes the cost...and hence the bound at each budget'; B invented 'different assumptions about time of recording', dropped 'at each budget'

### results-011 (attempt 1) B->C edits
- `in addition to those used for the exploratory studies` -> `separate from exploratory simulations` : A: streams separate from exploratory simulations (B: 'in addition to')
- `Figure~\ref{fig:power} shows results for the timing contrast, with control set at $.09$, and then lower values for the timing contrast.` -> `Figure~\ref{fig:power} compares the timing contrast and its control at $.09$, then lowers the threshold under the timing contrast.` : A: figure compares contrast and control at .09 then lowers the threshold; B said control set at .09 and 'lower values' (changed design description)

### results-013 (attempt 1) B->C edits
- `had an upper limit to the population proportion less than that of 2,` -> `had a smaller population upper risk than 2,` : A: 'population upper risk'
- `none of the 2 finer partitions had any streams certified` -> `neither finer partition had any streams certified` : A: neither finer partition
- `There is no apparent change in level of the profiles as a result of using the finer partitions, only increased uncertainty due to greater sampling variation.` -> `With no vertical shift in the profile, finer categories add sampling uncertainty without improving identification.` : statistical: A states a theoretical zero vertical shift in this control; B made it an empirical 'apparent' observation

### results-024 (attempt 1) B->C edits
- `would be at that time` -> `would be at the recorded deliberation time` : dangling 'at that time' (no antecedent); A: 'recorded deliberation time'
- `we can think of the time of deliberation as a proxy for the length of this delay` -> `the time of deliberation can be treated as a proxy for the length of this delay` : authorial first-person 'we' (pronoun policy); minimal passive

### results-026 (attempt 1) B->C edits
- `All labels are included at 60 seconds.` -> `All labels are available at 60 seconds.` : A: 'every label is available' (observed); 'included' ambiguous

### appendix-007 (attempt 1) B->C edits
- `issued a population certificate;` -> `had a population certificate;` : A: 'a population certificate' (existence at the population level), B said conditions 'issued' one (confusable with stream certificates)

### appendix-015 (attempt 1) B->C edits
- `set the two end points within $10^{-14}$` -> `bracketed the two boundaries to width $10^{-14}$` : technical term: A 'bracketed the two boundaries to width'; B 'set end points within' loses the bracketing method
- `The above refer only to calculation of the scalar value. A further 30 examples checked various aspects of the sequence of decisions.` -> `These tests concern the scalar population calculation. Thirty hand cases checked sequential decision logic.` : A: 'scalar population calculation' and 'Thirty hand cases checked sequential decision logic' (B lost 'population', 'hand', 'decision logic')

### appendix-016 (attempt 1) B->C edits
- `the same endpoint to bit precision, matching` -> `the same endpoint to bit precision for the raw confidence intervals, matching` : restored omitted object 'raw confidence intervals' (A)
- `The gaps may therefore be partly due to an inadequate feasible search; they should not be regarded as measures of optimal value or of a general bound.` -> `These gaps include any shortfall of the feasible search; they measure neither exact optimization error nor a uniform guarantee.` : A: 'include any shortfall' / 'neither exact optimization error nor a uniform guarantee' (B: 'partly due to inadequate search', 'optimal value or general bound' alters the claim)

## main-006 (abstract) B->C
A: original. B: attempt 1 (full) rejected (invented $O(n)$, 'two populations', 'time scale'); attempt 2 split in two halves. Part 1 of B (first six sentences) rejected: 'At the upper end ... all tests have size equal to or less than' misstates the certification ceiling, 'time to resolution merely shifts' loses 'finer timing', and 'determine precisely how this affects' loses the sharp-endpoint/threshold condition; original part 1 retained. Part 2 of B accepted with edits: 'certified using 50,000 observations ... compared to none using end point only' -> 'certified by 50,000 observations with 2 bands, and none did with endpoint data' (by = within the horizon; 'endpoint data' is the paper's term); last sentence restored to original (B dropped the qualification that finer observations cannot worsen optimal performance).
Further edits: digits '2' -> 'two', '100 out of 100' -> 'all 100' (number-word consistency with A).

## Pronoun pass (authorial we/our removed, minimal)
- main.tex: `We derive the sharp risk interval and identify exactly when the shift changes what any sequential procedure can achieve.` -> `The sharp risk interval is derived, along with an exact characterization of when the shift changes what any sequential procedure can achieve.`
- main.tex: `We provide a characterization of the optimal first-order sample cost, an equality condition for refinement, and linear-time tests at any given threshold.` -> `The optimal first-order sample cost is characterized, an equality condition for refinement is given, and linear-time checks for a fixed threshold are derived.`
- sections/identification.tex: `Once a case reaches age $H$, we observe $Z$ and, if $Z\ne *$, an accurate label $Y$.` -> `Once a case reaches age $H$, $Z$ is observed and, if $Z\ne *$, so is an accurate label $Y$.`
- sections/inference.tex: `We show how to reuse that region and how to decide` -> `This section shows how to reuse that region and how to decide`
- sections/limits.tex: `We ask when a valid rule can have power one,` -> `The question is when a valid rule can have power one,`
- sections/related_work.tex: `We impose the information bound directly, so` -> `Here the information bound is imposed directly, so`
- sections/related_work.tex: `We use a coordinatewise beta mixture because` -> `A coordinatewise beta mixture is used because`
- sections/results.tex: `We minimized over risk levels from $\beta$ to $.60$ on a grid with local refinement,` -> `The minimization ran over risk levels from $\beta$ to $.60$ on a grid with local refinement,`
- sections/results.tex: `but we did not prove global optimality over risk levels.` -> `but global optimality over risk levels was not proved.`
- sections/results.tex: `We used the strong contrast and its matched control at` -> `The strong contrast and its matched control were used at`
- sections/results.tex: `we allocated counts to the 17 finest categories` -> `counts were allocated to the 17 finest categories`
- sections/results.tex: `At each setting we inverted~\eqref{eq:mix} at` -> `At each setting, \eqref{eq:mix} was inverted at`
- sections/results.tex: `We compared $G_1$ alone with a decision search capped at 20,000 nodes.` -> `$G_1$ alone was compared with a decision search capped at 20,000 nodes.`

## Number-style restoration (digits -> original number words)
- results.tex panel (a)/(b): 2/8/0 -> two/Eight/none; appendix.tex: 4 partitions, 5 offsets, up to 8 solutions -> words; introduction.tex: probability 1 -> probability one.
