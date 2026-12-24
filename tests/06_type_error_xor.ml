# Type error: xor needs two booleans, but its right operand is an int
# expect ast: (let n 4 (xor (< n 5) n))
# expect check: TYPE ERROR: right operand of 'xor' must be bool, got int
let n = 4 in
n < 5 xor n
