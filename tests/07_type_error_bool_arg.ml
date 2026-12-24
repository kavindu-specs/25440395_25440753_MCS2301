# Type error: functions take an int, but double is called with a bool
# expect ast: (fun double x (* x 2) (call double (< 1 2)))
# expect check: TYPE ERROR: argument of 'double' must be int, got bool
let fun double(x) = x * 2 in
double(1 < 2)
