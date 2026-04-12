## nand2tetris project

This repository contains my implementation of the Hack computer platform, described in the book _Elements of Computing Systems_.
In this project a fully-fledged 16-bit computer platform including a compiler for an object-oriented high level language (_Jack_) are built from the ground up starting at logic gates. The correctness of the code is validated by the test scripts supplied by the book authors.

### Repo description
#### Hardware part
#### Project 1
    - basic logic gates AND, OR, XOR etc. plus their 16-bit versions
    - basic, multi-bit and multi-way multiplexor and demultiplexor
#### Project 2
    - half- and full-adder
    - arithmetic logical unit (ALU)
#### Project 3
    - registers and RAM starting at data flip-flop
    - 16-bit counter
#### Project 4
    - multiplication and I/O handling in assembler language
#### Project 5
    - memory, CPU, computer
#### Software part
#### Project 6
    - Hack assembler translating assembler code into machine language
#### Project 7-8
    - compiler backend: implementation of a virtual machine (stack-based)
    - program flow, function calling
#### Project 10-11
    - Jack compiler (frontend), based on Jack language grammar
    - tokenizer, recursive descent parser
    - symbol table, code generation
#### Project 12
    - operating system
    - implementation of Jack standard library
    - memory management, math utilities, string and array abstractions, keyboard input, screen drawing (pixels, lines, rectangles)



## Personal Notes
## TODO

- remove xml indentation logic and put it in separate parser
- clear cursor when program finishes
- check if labels are really unique (built-in labels are func_name$label)
- remove multiplication 2qy in Math.divide()
- implement best fit instead of first fit in memory alloc
- make jack compiler remove all vm files beforehand
- optional: implement screen scrolling
- check constructor and function behavior at compile and run time


## Notes
- my Math.divide function rounds towards zero, not negative int like the provided implementation, but in book it's also described like mine
- clear screen in Output.println commented out for test
- Memory/Main.jack only works when I supply my Array implementation. Is the supplied one different?
- my defrag algorithm can be optimized by defragmenting after appending, but makes only small difference
- my square-root algorithm searches from n/2 instead of n/2-1