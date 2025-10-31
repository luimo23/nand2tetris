// This file is part of www.nand2tetris.org
// and the book "The Elements of Computing Systems"
// by Nisan and Schocken, MIT Press.
// File name: projects/4/Mult.asm

// Multiplies R0 and R1 and stores the result in R2.
// (R0, R1, R2 refer to RAM[0], RAM[1], and RAM[2], respectively.)
// The algorithm is based on repetitive addition.

@R2
M=0

@R1
D=M
@END
D;JEQ //jump to end if R1=0

(LOOP)
@R0
D=M //load R0

@R2
M=D+M //add R0 to result

@R1
M=M-1 //decrement R1
D=M

@END
D;JEQ //jump if R1 zero

@LOOP
0;JMP
(END)

