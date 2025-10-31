import jack_compiler
from pathlib import Path
import difflib
import sys
import os
import traceback

if __name__ == '__main__':

    if len(sys.argv) < 2:
        path = os.getcwd()
    else:
        path = sys.argv[1]
    input_path = Path(path)
    
    #if input_path is dir, loop over all .jack files in that dir
    if input_path.is_dir():
        print("input is dir")
        out_path = input_path
        jack_files = list(input_path.glob('*.jack'))
    elif input_path.suffix == '.jack':
        print("input is jack file")
        out_path = input_path.parent
        jack_files = [input_path]
    
    print(f"{input_path=}")
    print(f"{jack_files=}")
    symbol_tables = []
    for jack_file in jack_files:
        print(f"Start compiling file {jack_file}.")
        jt = jack_compiler.JackTokenizer(jack_file)
        output_file = out_path / f"{jack_file.stem}.xml"
        jc = jack_compiler.CompilationEngine(jt,output_file)

        #initial advance
        if jt.hasMoreTokens():
            jt.advance()
        try:
            if jt.current_token == 'class':
                jc.CompileClass()
                #process multiple classes
                #introduce compileType function
        except Exception as e:
            print(traceback.format_exc())
            print(e)
        print(f"file {output_file} written.")
        jc.close()
        jc.vm_writer.close()
        symbol_tables.append(jc.symbol_table._symbolTable)