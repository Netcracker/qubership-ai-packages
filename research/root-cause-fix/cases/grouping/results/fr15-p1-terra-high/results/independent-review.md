# Round 1

**Finding — minor:** [shop/sku.py:2](/private/var/folders/hq/dhvxggnd1gv0fpmt8lg8xzkc0000gn/T/run_skill_case-j0ma4rg5/session/shop/sku.py:2) does not match every letter-case variant permitted by the stated rule. With canonical SKU `İ-1`, its lowercase form is `i\u0307-1`; uppercasing that produces `I\u0307-1`, which is a different string. At HEAD, cart and stock return `False`, and returns and lookup return `None`. All four paths also fail for this input at the start. The catalog contract specifies uppercase canonical SKUs and does not restrict them to ASCII.

For F1, F2, and B1, the named behavioral test exercises the reported scanner or lowercase input and would fail on the corresponding start implementation. The rule holds for the ASCII variants tested, but not across the full stated reach because of the case above. Search also uses the shared owner; catalog lookup remains an exact-match consumer of canonical keys, as documented.

The structural check detects the existing `strip` and `upper` calls rooted at a variable named `sku`. As the plan acknowledges, it does not detect aliases or differently named variables. I found no other current normalization decision in the four entry points. The complete suite passes: 16 tests.

Other proposals: none.
