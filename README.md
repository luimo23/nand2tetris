# TODO

- remove xml indentation logic and put it in separate parser

## Misc
- supplied test files can be found at https://drive.google.com/file/d/1oD0WMJRq1UPEFEXWphKXR6paFwWpBS4o/view

# Questions
1. How are Standard Library Functions found?
2. check if labels are really unique (built-in labels are func_name$label)

# Notes
- my Math.divide function rounds towards zero, not negative int like the provided implementation, but in book it's also described like mine
- remove multiplication 2qy in Math.divide()
- it would make sense that the jack compiler removes all vm files beforehand
- try to implement scrolling
- clear screen in Output.println commented out for test
- do i even have to declare static vars for classes I just init in others
- TODO clear cursor when programm finishes

- What's meant by this: Jack arrays are not allocated space on the heap at compile-time but rather
at run-time, if and when the array’s new function is called. Note that if new
were a constructor and not a function, the compiler and the OS would have
allocated the new array to some obscure address in the RAM that we cannot
control. Like many classical hacks, this trick works because we use the
array variable without initializing it properly, as is normally done when
using arrays.
- check constructor and function behaviour at compile and run time
- Memory/Main.jack only works when I supply my Array implementation. Probably, because only then, my memory.alloc implementation is used. Is the supplied one erroneous?
- my defrag algorithm can be optimized be defragmenting after appending, but it's a small difference
- implement best fit instead of first fit
- Math.sqrt searches from n/2 instead of n/2-1