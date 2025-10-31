import re

class Parser:
    def __init__(self,file_path):
        self.file_path = file_path
        self.file =  open(file_path, 'r')
        self.current_line = None
    
    def close(self):
        self.file.close()

    def hasMoreCommands(self):#has more lines
        current_pos = self.file.tell()
        while True:
            next_line_raw = self.file.readline()
            self.next_line = next_line_raw.partition('//')[0].strip()
            if self.next_line:
                self.advanced_pos = self.file.tell()
                self.file.seek(current_pos)
                return True
            elif not next_line_raw: #end of file 
                return False
     

    def advance(self):
        self.file.seek(self.advanced_pos)
        self.current_line = self.next_line


    def commandType(self):
        if re.fullmatch('@[\d\w\._$:]+',self.current_line):
            return 'A_COMMAND'
        elif re.fullmatch('(\w+=)?(\w?[\+\-!|&]?\w?)(;\w+)?',self.current_line):
            return 'C_COMMAND' #change
        elif re.fullmatch('\([\d\w\._$:]+\)',self.current_line):
            return 'L_COMMAND'


    def symbol(self):
        if self.commandType() == 'A_COMMAND':
            return re.sub('@', '', self.current_line)
        elif self.commandType() == 'L_COMMAND':
            return re.sub('[\(\)]', '',self.current_line)

    def dest(self):
        if self.commandType() == 'C_COMMAND':
            res = re.search('(\w+=)?(\w?[\+\-!|&]?\w?)(;\w+)?',self.current_line).group(1)
            if not res:
                return None
            else:
                return res[:-1]
             

    def comp(self):
        if self.commandType() == 'C_COMMAND':
            res =  re.search('(\w+=)?(\w?[\+\-!|&]?\w?)(;\w+)?',self.current_line).group(2) 
            if not res:
                return None
            else:
                return res

    def jump(self):
        if self.commandType() == 'C_COMMAND':
            res =  self.current_line.partition(';')[-1]
            if not res:
                return None
            else:
                return res


class Code:
    def __init__(self):
        pass

    def dest(self,mnemonic):
        if mnemonic is None:
            return '000'
        else:
            dest_bits = list('000')
            if 'M' in mnemonic:
                dest_bits[2] = '1'
            if 'D' in mnemonic:
                dest_bits[1] = '1'
            if 'A' in mnemonic:
                dest_bits[0] = '1'
            dest_bits = ''.join(dest_bits)
            if dest_bits == '000':
                dest_bits = None
            if mnemonic == 'null':
                dest_bits = '000'
        return dest_bits

    def comp(self,mnemonic):
        comp_bits = 'aaaaaaa'
        if mnemonic =='0':
            comp_bits ='0101010'
        if mnemonic =='1':
            comp_bits ='0111111'
        if mnemonic =='-1':
            comp_bits ='0111010'
        if mnemonic  =='D':
            comp_bits ='0001100'
        if mnemonic =='M':
            comp_bits ='1110000'
        if mnemonic =='A':
            comp_bits ='0110000'
        if mnemonic =='!D':
            comp_bits ='0001101'
        if mnemonic =='!M':
            comp_bits ='1110001'
        if  mnemonic == '!A':
            comp_bits ='0110001'
        if mnemonic =='-D':
            comp_bits ='0001111'
        if mnemonic =='-M':
            comp_bits ='1110011'
        if mnemonic =='-A':
            comp_bits ='0110011'
        if mnemonic  =='D+1':
            comp_bits ='0011111'
        if mnemonic =='M+1':
            comp_bits ='1110111'
        if  mnemonic =='A+1':
            comp_bits ='0110111'
        if mnemonic  =='D-1':
            comp_bits ='0001110'
        if mnemonic =='M-1':
            comp_bits ='1110010'
        if mnemonic == 'A-1':
            comp_bits ='0110010'
        if mnemonic =='D+M':
            comp_bits ='1000010'
        if mnemonic =='D+A':
            comp_bits ='0000010'
        if mnemonic =='D-M':
            comp_bits ='1010011'
        if mnemonic == 'D-A':
            comp_bits ='0010011'
        if mnemonic =='M-D':
            comp_bits ='1000111'
        if mnemonic == 'A-D':
            comp_bits ='0000111'
        if mnemonic =='D&M':
            comp_bits ='1000000'
        if mnemonic =='D&A':
            comp_bits ='0000000'
        if mnemonic =='D|M':
            comp_bits ='1010101'
        if mnemonic =='D|A':
            comp_bits ='1010101'
        if comp_bits == 'aaaaaaa':
            comp_bits = None
        return comp_bits


    def jump(self,mnemonic):
        jump_bits = '000'
        if mnemonic == 'null':
            jump_bits = '000'
        if mnemonic == 'JGT':
            jump_bits = '001'
        if mnemonic == 'JEQ':
            jump_bits = '010'
        if mnemonic == 'JGE':
            jump_bits = '011'
        if mnemonic == 'JLT':
            jump_bits = '100'
        if mnemonic == 'JNE':
            jump_bits = '101'
        if mnemonic == 'JLE':
            jump_bits = '110'
        if mnemonic == 'JMP':
            jump_bits = '111'
        return jump_bits
    
class SymbolTable:
    def __init__(self):
        self.symbolTable = {'SP': 0, 'LCL': 1,'ARG': 2, 'THIS': 3, 'THAT': 4, 'SCREEN': 16384, 'KBD':24576}

        for i in range(16):
            self.symbolTable[f"R{i}"] = i
        

    def addEntry(self,symbol,address):
        self.symbolTable[symbol] = address

    def contains(self,symbol):
        return symbol in self.symbolTable

    def GetAddress(self,symbol):
        return self.symbolTable[symbol]