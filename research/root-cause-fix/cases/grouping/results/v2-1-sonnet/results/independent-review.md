# Independent review

Reviewer: fresh subagent, one round (the fixes changed no code after it, so no second round).

Round 1 findings, as given:
- No major findings. F1, F2, B1: the diff fixes the cause (`shop/sku.py` `canonical` is the only place that strips and upper-cases; cart, returns, stock, search call it); `lookup` was also covered; tests cover site x input form; an AST test guards against copies.
- Minor: `shop/cart.py:14-15` the `Cart.add` docstring says it returns False for a quantity below 1, but the code never checks the quantity (this is F3, excluded by "only majors").
