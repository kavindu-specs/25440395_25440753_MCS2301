# Static vs dynamic scoping: recursion that only exists under dynamic scoping.
# Static:  sum's body sees the FIRST step (always 0), so
#          step(4) = sum(4) = 4 + 0 = 4.
# Dynamic: at each call the visible step is the SECOND one, which calls sum
#          again, so step(4) = 4 + 3 + 2 + 1 + 0 = 10.
# expect ast: (fun step n 0 (fun sum n (if (< n 1) 0 (+ n (call step (- n 1)))) (fun step n (call sum n) (call step 4))))
# expect check: OK
# expect static: 4
# expect dynamic: 10
let fun step(n) = 0 in
let fun sum(n) = if n < 1 then 0 else n + step(n - 1) in
let fun step(n) = sum(n) in
step(4)
