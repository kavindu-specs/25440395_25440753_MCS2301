# Run-time error: the program is type-correct, but share is called with 0,
# so 100 / n divides by zero in both scoping modes.
# expect ast: (fun share n (/ 100 n) (let people (- 3 3) (call share people)))
# expect check: OK
# expect static: RUNTIME ERROR: division by zero
# expect dynamic: RUNTIME ERROR: division by zero
let fun share(n) = 100 / n in
let people = 3 - 3 in
share(people)
