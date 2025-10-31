from Parser import Parser
from CodeWriter import CodeWriter
from pathlib import Path
import re
import sys
import os

input_path = Path(sys.argv[1])
output_filename = sys.argv[2]
output_path = input_path.parent / output_filename
paths =[]
if input_path.is_dir():
    paths = list(input_path.glob('*.vm'))
if input_path.is_file():
    paths.append(input_path)
print(f"Paths of VM files:\n {paths}")
codewriter = CodeWriter(output_path)


counter = 0
SP=256
if input_path.is_dir():
    codewriter.writeInit()
    print("bootstrap code written\n")
for path in paths:
    parser = Parser(path)
    codewriter.set_FileName(path)
    while parser.hasMoreCommands():
        asm_code = ''
        parser.advance()
        counter += 1
        ctype = parser.commandType()
        if ctype == 'C_RETURN':
            arg1 = None
        else:
            arg1 = parser.arg1()
        if ctype in ('C_POP','C_PUSH','C_FUNCTION','C_CALL'):
            arg2 = parser.arg2()
        else:
            arg2 = None
        
        #codewriter.output_file.write(f'// {path.name} {parser.current_line} l{parser.current_line_num}\n')
        if parser.commandType() == 'C_ARITHMETIC':
           codewriter.writeArithmetic(parser.current_line,label_suffix=counter)

        if parser.commandType() in ('C_PUSH','C_POP'):
           codewriter.WritePushPop(ctype,arg1,arg2)
        
        if parser.commandType() == 'C_LABEL':
           codewriter.writeLabel(arg1)
        
        if parser.commandType() == 'C_GOTO':
           codewriter.writeGoto(arg1)

        if parser.commandType() == 'C_IF':
           codewriter.writeIf(arg1)

        if parser.commandType() == 'C_CALL':
           codewriter.writeCall(functionName=arg1,numArgs=arg2)

        if parser.commandType() == 'C_FUNCTION':
           codewriter.writeFunction(functionName=arg1,numArgs=arg2)

        if parser.commandType() == 'C_RETURN':
           codewriter.writeReturn()
    parser.close()
        

codewriter.close()        