TID   x1
ADD   x2, x1, x1
ADD   x3, x2, x2
STORE x1, 64(x3)
BAR
LOAD  x4, 64(x3)
HALT

