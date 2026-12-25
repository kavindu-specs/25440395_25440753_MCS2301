# Parse error: comparisons are non-associative, so 1 < 2 < 3 is not allowed.
# After 1 < 2 the grammar allows no second comparison, so the parser expects
# the end of the input but finds the second '<' (line 5, column 7).
# expect ast: PARSE ERROR at 5:7
1 < 2 < 3
