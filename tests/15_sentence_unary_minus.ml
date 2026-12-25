# Test sentence 2: construct A (unary minus) binds looser than ^ and
# tighter than *, so - 2 ^ 2 * 3 = (-(2 ^ 2)) * 3 = -12.
# expect ast: (* (neg (^ 2 2)) 3)
# expect check: OK
# expect static: -12
# expect dynamic: -12
- 2 ^ 2 * 3
