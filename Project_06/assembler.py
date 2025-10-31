from assembler_modules import Parser, Code, SymbolTable
from pathlib import Path
import re
import sys

path = Path(sys.argv[1])

parser_symbols = Parser(path)
parser_code = Parser(path)
Code = Code()
symbolTable = SymbolTable()
#parse symbols
rom_line = 0
while parser_symbols.hasMoreCommands():
    parser_symbols.advance()
    if parser_symbols.commandType() == 'A_COMMAND' or parser_symbols.commandType() == 'C_COMMAND':
        rom_line += 1
    if parser_symbols.commandType() == 'L_COMMAND':
        symbol = parser_symbols.symbol()
        symbolTable.addEntry(symbol, rom_line)
parser_symbols.close()
var_address = 16

with open(path.stem+".hack","w") as output_file:
    while parser_code.hasMoreCommands():
        parser_code.advance()
        if parser_code.commandType() == 'C_COMMAND':
            code = '111'+Code.comp(parser_code.comp())+Code.dest(parser_code.dest())+Code.jump(parser_code.jump())
            output_file.write(code+'\n')
        elif parser_code.commandType() == 'A_COMMAND':
            symbol = parser_code.symbol()
            if re.fullmatch('[\d]+',symbol):
                instr = int(symbol)
            else:
                if symbolTable.contains(symbol):
                    instr = symbolTable.GetAddress(symbol)
                else:
                    symbolTable.addEntry(symbol,var_address)
                    instr = var_address
                    var_address += 1
            code = '0'+ f'{instr:015b}'
            output_file.write(code+'\n')
            
parser_code.close()