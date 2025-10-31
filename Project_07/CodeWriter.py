class CodeWriter:
    def __init__(self,output_file):
        with open(output_file,'w'):
            pass #truncate file
        self.output_file = open(output_file,'a')
        self.funCallCount = {}

    def set_FileName(self,file_name):
        self.file_name = file_name
        print(f'translation of file {self.file_name} started')

    def writeArithmetic(self,command,label_suffix):
        #2 unary and 7 binary operations
        if command == 'not':
            asm_code = '@SP\nA=M-1\nM=!M'
        if command == 'neg':
            asm_code = '@SP\nA=M-1\nM=-M'
        if command == 'add':
            asm_code = '@SP\nA=M-1\nD=M\nA=A-1\nD=D+M\nM=D\n@SP\nM=M-1'
        if command == 'sub':
            asm_code = '@SP\nA=M-1\nD=M\nA=A-1\nD=D-M\nD=-D\nM=D\n@SP\nM=M-1'
        if command == 'and':
            asm_code = '@SP\nA=M-1\nD=M\nA=A-1\nD=D&M\nM=D\n@SP\nM=M-1'
        if command == 'or':
            asm_code = '@SP\nA=M-1\nD=M\nA=A-1\nD=D|M\nM=D\n@SP\nM=M-1'
        if command == 'eq':
            asm_code = f'@SP\nA=M-1\nA=A-1\nD=A\n@R13\nM=D\n@SP\nA=M-1\nD=M\nA=A-1\nD=D-M\n@EQUAL_{label_suffix}\nD;JEQ\n@R13\nA=M\nM=0\n@decSP_{label_suffix}\n0;JMP\n(EQUAL_{label_suffix})\n@R13\nA=M\nM=-1\n(decSP_{label_suffix})\n@SP\nM=M-1'
        if command == 'gt':
            asm_code = f'@SP\nA=M-1\nA=A-1\nD=A\n@R13\nM=D\n@SP\nA=M-1\nD=M\nA=A-1\nD=D-M\nD=-D\n@isGreaterThan_{label_suffix}\nD;JGT\n@R13\nA=M\nM=0\n@decSP_{label_suffix}\n0;JMP\n(isGreaterThan_{label_suffix})\n@R13\nA=M\nM=-1\n(decSP_{label_suffix})\n@SP\nM=M-1\n'
        if command == 'lt':
            asm_code = f'@SP\nA=M-1\nA=A-1\nD=A\n@R13\nM=D\n@SP\nA=M-1\nD=M\nA=A-1\nD=D-M\nD=-D\n@isLessThan_{label_suffix}\nD;JLT\n@R13\nA=M\nM=0\n@decSP_{label_suffix}\n0;JMP\n(isLessThan_{label_suffix})\n@R13\nA=M\nM=-1\n(decSP_{label_suffix})\n@SP\nM=M-1\n'
        self.output_file.write(asm_code+'\n')

    def WritePushPop(self,command,segment,index):
        if segment == 'local':
            seg = 'LCL'
        if segment == 'argument':
            seg = 'ARG'
        if segment == 'this':
            seg = segment.upper()
        if segment == 'that':
            seg = segment.upper()
        if segment == 'pointer':
            #A=A+D statt A=M+D
            if index == '0':
                seg = 'THIS'
            if index == '1':
                seg = 'THAT'
            index = 0
        if segment == 'temp':
            seg = 'R5'
        if segment == 'constant':
            seg = 0
        if command == 'C_PUSH':
            if segment == 'constant':
                asm_code0 = f'@{index}\nD=A\n@{seg}\nD=D+A\n'
            elif segment  == 'static':
                asm_code0 = f'@{self.file_name.stem}.{index}\nD=M\n'
            elif segment in ('temp','pointer'):
                asm_code0 = f'@{index}\nD=A\n@{seg}\nA=D+A\nD=M\n'
            else:
                asm_code0 = f'@{index}\nD=A\n@{seg}\nA=D+M\nD=M\n'
            asm_code = asm_code0 + f'@SP\nA=M\nM=D\n@SP\nM=M+1'
        if command == 'C_POP':
            if segment == 'static':
                asm_code0 = f'@{self.file_name.stem}.{index}\nD=A\n@R13\nM=D\n'
            elif segment in ('temp','pointer'):#direct addressing
                asm_code0 = f'@{index}\nD=A\n@{seg}\nD=D+A\n@R13\nM=D\n'
            else:
                asm_code0 =  f'@{index}\nD=A\n@{seg}\nD=D+M\n@R13\nM=D\n'
            asm_code = asm_code0 + '@SP\nA=M-1\nD=M\n@R13\nA=M\nM=D\n@SP\nM=M-1'
        self.output_file.write(asm_code+'\n')
    
    def writeInit(self):
        self.output_file.write(f"@256\nD=A\n@SP\nM=D\n")
        self.writeCall('Sys.init',0)

    def writeLabel(self,label):
        self.output_file.write(f"({label})\n")

    def writeGoto(self,label):
        self.output_file.write(f"@{label}\n0;JMP\n")

    def writeIf(self,label):
        self.output_file.write(f"@SP\nM=M-1\nA=M\nD=M\n@{label}\nD;JNE\n")

    def writeCall(self,functionName,numArgs):
        if functionName in self.funCallCount:
             self.funCallCount[functionName]+=1
        else:
            self.funCallCount[functionName] = 1

        num = self.funCallCount[functionName]
        push_ret_addr = f"@{functionName}_return_{num}\nD=A\n@SP\nA=M\nM=D\n@SP\nM=M+1\n"
        push_LCL = f"@LCL\nD=A\nD=M\n@SP\nA=M\nM=D\n@SP\nM=M+1\n"
        push_ARG = f"@ARG\nD=A\nD=M\n@SP\nA=M\nM=D\n@SP\nM=M+1\n"
        push_THIS = f"@THIS\nD=A\nD=M\n@SP\nA=M\nM=D\n@SP\nM=M+1\n"
        push_THAT = f"@THAT\nD=A\nD=M\n@SP\nA=M\nM=D\n@SP\nM=M+1\n"
        repoint_ARG = f"@5\nD=A\n@{numArgs}\nD=D+A\n@SP\nD=M-D\n@ARG\nM=D\n" #ARG = SP-numArgs-5
        LCL_eq_SP = f"@SP\nD=M\n@LCL\nM=D\n"
        goto_f = f"@{functionName}_entry\n0;JMP\n"
        write_label = f"({functionName}_return_{num})\n"
        self.output_file.write(push_ret_addr+push_LCL+push_ARG+push_THIS+push_THAT+repoint_ARG+LCL_eq_SP+goto_f+write_label)
    


    def writeReturn(self):
        frame = "@LCL\nD=M\n@R14\nM=D\n"
        ret_adr = "@5\nD=A\n@R14\nA=M-D\nD=M\n@R15\nM=D\n"
        self.output_file.write(frame+ret_adr)
        self.WritePushPop('C_POP','argument','0') #repos_ret_value
        SP = "@ARG\nD=M\n@SP\nM=D+1\n"
        restore_THAT = "@R14\nA=M-1\nD=M\n@THAT\nM=D\n"
        restore_THIS = "@2\nD=A\n@R14\nA=M-D\nD=M\n@THIS\nM=D\n"
        restore_ARG = "@3\nD=A\n@R14\nA=M-D\nD=M\n@ARG\nM=D\n"
        restore_LCL = "@4\nD=A\n@R14\nA=M-D\nD=M\n@LCL\nM=D\n"
        goto_ret = "@R15\nA=M\n0;JMP\n"
        self.output_file.write(SP+restore_THAT+restore_THIS+restore_ARG+restore_LCL+goto_ret)

    def writeFunction(self,functionName,numArgs):
        self.output_file.write(f"({functionName}_entry)\n")
        for i in range(int(numArgs)):
            self.WritePushPop('C_PUSH','constant',0)
    
    def close(self):
        self.output_file.close()







