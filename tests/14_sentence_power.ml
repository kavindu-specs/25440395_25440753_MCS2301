# Test sentence 1 (Task 1), with d1 = 5: ^ is left-associative, so
# 2 ^ 3 ^ 2 = (2 ^ 3) ^ 2 = 64, and 64 - 4 - 1 * 5 = 55.
# expect ast: (- (- (^ (^ 2 3) 2) 4) (* 1 5))
# expect check: OK
# expect static: 55
# expect dynamic: 55
2 ^ 3 ^ 2 - 4 - 1 * 5
