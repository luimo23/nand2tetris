// This file is part of www.nand2tetris.org
// and the book "The Elements of Computing Systems"
// by Nisan and Schocken, MIT Press.
// File name: projects/4/Fill.asm

// Runs an infinite loop that listens to the keyboard input. 
// When a key is pressed (any key), the program blackens the screen,
// i.e. writes "black" in every pixel. When no key is pressed, 
// the screen should be cleared.



@SCREEN
D=A //current pixel address
@R0
M=D //save  pixel at R0

(LOOP)
//check if keyboard button is pressed
@24576
D=M
//if not >0, jump to end
@END
D;JLE
//fetch current pixel
@R0
AD=M

M=-1 //turn 16 pixels black
D=D+1
@R0
M=D //save incremented pixel
@LOOP
0;JMP

(END)
//clearing section
@R0
AD=M

M=0 //turn 16 pixels black
D=D-1
@R0
M=D //save incremented pixel


@LOOP
0;JMP



