# Draft changes under discussion (claims to evaluate, not decisions)

1. root-cause-fix section 2, a new paragraph after the rule:

> A rule holds only where the code can compute its property from what it has at the place that decides it. A source check cannot tell the type of the value a method is called on, and a retry policy cannot tell whether a timed-out request reached the server. Where the rule as written needs such a fact, any approximation of it fails on the next input a review tries. State the rule over the inputs the code can tell apart and take the rest out of the decision: the shape is `narrows` (section 7), and the record names the inputs left out. A fix that would supply the fact, such as a type checker, is a fix that needs what the repository does not have.

   and the intro bullet "a fix that needs what the repository does not have: ..." gains ", or a fact the code cannot get where it decides (section 2)".

2. address-review step 5: replace "Either stop ends steps 5 and 6" with: the stop ends step 5; step 6 runs once over all commits, and its findings go to the hand-back, not to new fixes.
