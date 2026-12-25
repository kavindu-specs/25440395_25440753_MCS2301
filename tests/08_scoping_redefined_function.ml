# Static vs dynamic scoping: f calls g, and g is redefined before f is called.
# Static:  f's body sees the environment where f was DEFINED, where g(x) = x + 1,
#          so f(5) = 6.
# Dynamic: f's body sees the environment at the CALL, where g(x) = x * 10,
#          so f(5) = 50.
# expect ast: (fun g x (+ x 1) (fun f x (call g x) (fun g x (* x 10) (call f 5))))
# expect check: OK
# expect static: 6
# expect dynamic: 50
let fun g(x) = x + 1 in
let fun f(x) = g(x) in
let fun g(x) = x * 10 in
f(5)
