# Test sentence 3: construct B (xor) sits between or and and, so
# true or false xor true and false = true or (false xor (true and false)).
# expect ast: (or true (xor false (and true false)))
# expect check: OK
# expect static: true
# expect dynamic: true
true or false xor true and false
