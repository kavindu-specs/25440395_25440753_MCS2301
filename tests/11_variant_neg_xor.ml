# Both variant constructs: unary minus (d1 = 5) and xor (d2 = 3).
# - 2 ^ 2 is -(2 ^ 2) = -4, because unary minus is looser than ^.
# a < 0 xor abs(a) == 4 groups as (a < 0) xor (abs(a) == 4), because
# comparisons bind tighter than xor; true xor true = false.
# The else branch is abs(a) * -(3 ^ 2) = 4 * -9 = -36.
# expect ast: (let a (neg (^ 2 2)) (fun abs n (if (< n 0) (neg n) n) (if (xor (< a 0) (== (call abs a) 4)) 0 (* (call abs a) (neg (^ 3 2))))))
# expect check: OK
# expect static: -36
# expect dynamic: -36
let a = - 2 ^ 2 in
let fun abs(n) = if n < 0 then - n else n in
if a < 0 xor abs(a) == 4 then 0 else abs(a) * - 3 ^ 2
