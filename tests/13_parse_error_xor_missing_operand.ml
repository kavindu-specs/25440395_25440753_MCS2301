# Parse error: xor needs a right operand, but ')' follows it directly,
# so the parser expects an expression at the ')' (line 4, column 10).
# expect ast: PARSE ERROR at 4:10
(true xor) and false
