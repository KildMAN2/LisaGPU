TID   x1
ADDI  x5, x0, 256
ADDI  x6, x0, 512
ADDI  x7, x0, 768
ADD   x2, x1, x1
ADD   x2, x2, x2
ADD   x5, x5, x2
ADD   x6, x6, x2
ADD   x7, x7, x2
LOAD  x1, 0(x5)
LOAD  x2, 0(x6)
ADD   x3, x1, x2
STORE x3, 0(x7)
BAR
HALT

