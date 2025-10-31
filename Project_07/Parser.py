class Parser:
    #one parser per .vm file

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
        if 'push' in self.current_line:
            return 'C_PUSH'
        elif 'pop' in self.current_line:
            return 'C_POP'
        elif self.current_line.partition('//')[0].strip() in ('not','eq','gt','lt','add','sub','and','or','neg'):
            return 'C_ARITHMETIC'
        elif 'label' in self.current_line:
            return 'C_LABEL'
        elif 'if-goto' in self.current_line:
            return 'C_IF'
        elif 'goto' in self.current_line:
            return 'C_GOTO'
        elif 'function' in self.current_line:
            return 'C_FUNCTION'
        elif 'call' in self.current_line:
            return 'C_CALL'
        elif 'return' in self.current_line:
            return 'C_RETURN'

    def arg1(self):
        if self.commandType() == 'C_RETURN':
            raise ValueError('C_RETURN command has no arg1.')
        if self.commandType() == 'C_ARITHMETIC':
            return self.current_line
        else:
            return self.current_line.split(" ")[1]
        
    def arg2(self):
        if self.commandType() in ('C_POP','C_PUSH','C_FUNCTION','C_CALL'):
            return self.current_line.split(" ")[2]
        else:
            raise ValueError('No arg2 for this command type.')