import re
from pathlib import Path
from functools import wraps


class JackAnalyzer:
    pass


class JackTokenizer:
    def __init__(self,file_path):
        self.file_path = Path(file_path)
        self.file =  open(file_path, 'r')
        self.current_line = None
        self.current_token = None
    
    def close(self):
        self.file.close()
#todo finditer
    def _read_next_line(self):
        #only line comments for now
        current_pos = self.file.tell()
        in_comment = False
        while True:
            self.next_line_raw = self.file.readline()
            if not self.next_line_raw:
                return False
            self.next_line = self.next_line_raw.split('//')[0].strip()
            #remove multiline comments
            comment_start0 = '/*' in self.next_line_raw and not in_comment
            if comment_start0:
                self.next_line = self.next_line_raw.split('/*')[0].strip()
            comment_start1 = '/**' in self.next_line_raw and not in_comment
            if comment_start1:
                self.next_line = self.next_line_raw.split('/**')[0].strip()
            comment_end = '*/' in self.next_line_raw and (in_comment or comment_start0 or comment_start1)
            if comment_end:
                self.next_line = self.next_line_raw.split('*/')[-1].strip()
            if self.next_line and not in_comment:
                self.advanced_pos = self.file.tell()
                self.file.seek(current_pos)
                self.keyword_pattern = r'\bclass\b|\bconstructor\b|\bfunction\b|\bmethod\b|\bfield\b|\bstatic\b|\bvar\b|\bint\b|\bchar\b|\bboolean\b|\bvoid\b|\btrue\b|\bfalse\b|\bnull\b|\bthis\b|\blet\b|\bdo\b|\bif\b|\belse\b|\bwhile\b|\breturn\b'
                self.integer_pattern = r'\b\d+\b'
                self.symbol_pattern = r'[{}()[\].,;+\-*/&|<>=~]'
                self.string_pattern = r'"[^"\n]+"'
                self.identifier_pattern = r'\b(?!\d)[\w]+\b'
                self.combined_pattern = f"{self.keyword_pattern}|{self.symbol_pattern}|{self.integer_pattern}|{self.string_pattern}|{self.identifier_pattern}"
                self.token_list = re.findall(self.combined_pattern,self.next_line)#finditer also possible
                self.token_iter = iter(self.token_list)
                return True
            in_comment = (comment_start0 or comment_start1 or in_comment) and not comment_end
            

    def hasMoreTokens(self):
        if self.file.tell() == 0:
            self._read_next_line()

        try:
            self.next_token = next(self.token_iter)
            return True
        except StopIteration:
            if self._read_next_line():
                self.next_token = next(self.token_iter)
                return True
            else:
                return False


    def advance(self):
        self.file.seek(self.advanced_pos)
        self.current_line = self.next_line
        self.current_token = self.next_token
        
    def tokenType(self):
        if re.match(self.keyword_pattern,self.current_token):
            self.token_type = "KEYWORD"
        elif re.match(self.integer_pattern,self.current_token):
            self.token_type = "INT_CONST"
        elif re.match(self.symbol_pattern,self.current_token):
            self.token_type = "SYMBOL"
        elif re.match(self.string_pattern,self.current_token):
            self.token_type = "STRING_CONST"
        elif re.match(self.identifier_pattern,self.current_token):
            self.token_type = "IDENTIFIER"
        return self.token_type
    def keyWord(self):
        if self.token_type == "KEYWORD":
            self.current_token_text = self.current_token#.upper()
            return self.current_token_text
    def symbol(self):
        if self.token_type == "SYMBOL":
            self.current_token_text = self.current_token
            if self.current_token_text == '<':
                self.current_token_text = '&lt;'
            elif self.current_token_text == '>':
                self.current_token_text = '&gt;'
            elif self.current_token_text == '&':
                self.current_token_text = '&amp;'
            elif self.current_token_text == '"':
                self.current_token_text = '&quot;'
            return self.current_token_text
    def identifier(self):
        if self.token_type == "IDENTIFIER":
            self.current_token_text = self.current_token
            return self.current_token_text
    def intVal(self):
        if self.token_type == "INT_CONST":
            self.current_token_text = self.current_token
            return self.current_token_text
    def stringVal(self):
        if self.token_type == "STRING_CONST":
            self.current_token_text = self.current_token[1:-1]
            return self.current_token_text
    
    def token_text(self):
        if self.token_type == "KEYWORD":
            return self.keyWord()
        if self.token_type == "SYMBOL":
            return self.symbol()
        if self.token_type == "IDENTIFIER":
            return self.identifier()
        if self.token_type == "INT_CONST":
            return self.intVal()
        if self.token_type == "STRING_CONST":
            return self.stringVal()


class CompilationEngine:
    def __init__(self,tokenizer,output_file_path):
        #self.input_file = open(input_file_path,'r')
        self.tokenizer = tokenizer #insert tokenizer object
        with open(output_file_path,'w') as f:
            pass

        self.output_file = open(output_file_path,'a')

        output_file_path_vm = output_file_path.with_suffix(".vm")
        self.vm_writer = VMWriter(output_file_path_vm)
        self.indent = ''
        self.vm_op_map = {'+': 'add','-': 'sub','&': 'and','|': 'or','<': 'lt','>': 'gt','=': 'eq'}
        self.vm_kind_map = {'static': 'static','field': 'this','arg': 'argument','var': 'local'}
        self.vm_label_index = 0

    @staticmethod
    def add_indent(func):
        @wraps(func)
        def wrapper(self,*args, **kwargs):
            self.indent += "  "
            result = func(self,*args, **kwargs)
            self.indent = self.indent[:-2]
            return result
        return wrapper
    
    
    @add_indent
    def write_tags2(self,tag,text=None):
        if not text:
            text = self.tokenizer.current_token_text
        if self.tokenizer.token_type == 'IDENTIFIER':
            self.output_file.write(f"{self.indent}<{tag}>\n")
            self.indent += '  '
            self.output_file.write(f"{self.indent}<name> {text} </name>\n")
            self.output_file.write(f"{self.indent}<category> {self.tokenizer.symbol_category} </category>\n")
            self.output_file.write(f"{self.indent}<usage> {self.tokenizer.symbol_usage} </usage>\n")
            self.output_file.write(f"{self.indent}<index> {self.tokenizer.symbol_index} </index>\n")
            self.indent = self.indent[:2]
            self.output_file.write(f"{self.indent}</{tag}>\n")
        else:
            self.output_file.write(f"{self.indent}<{tag}> {text} </{tag}>\n")

    @add_indent
    def write_tags(self,tag,text=None):
        if not text:
            text = self.tokenizer.current_token_text
        self.output_file.write(f"{self.indent}<{tag}> {text} </{tag}>\n")

    def advance_tokenizer(self):
        if self.tokenizer.hasMoreTokens():
            self.tokenizer.advance()
        else:
            print("No more tokens!")
    
    @staticmethod
    def surround_with_tags(tag_text):
        def surround_with_tags_inner(func):
            @wraps(func)
            def wrapper(self,*args, **kwargs):
                self.output_file.write(f"{self.indent}<{tag_text}>\n")
                result = func(self,*args, **kwargs)
                self.output_file.write(f"{self.indent}</{tag_text}>\n")
                return result
            return wrapper
        return surround_with_tags_inner

    def process_token(self,text):
        if not isinstance(text,list):
            text = [text]
        if self.tokenizer.current_token in text:
            token_type = self.tokenizer.tokenType()
            self.process_token_type(token_type)
        
    def process_token_type(self,token_type_compare):
        token_type = self.tokenizer.tokenType().lower()
        if token_type == token_type_compare.lower():
            #override tag
            if token_type_compare == "INT_CONST":
                tag = "integerConstant"
            elif token_type_compare == "STRING_CONST":
                tag = "stringConstant"
            else:
                tag = self.tokenizer.tokenType().lower()
            current_token_text = self.tokenizer.token_text()
            self.write_tags2(tag)
        else:
            raise Exception("Jack Syntax Error")
        self.advance_tokenizer()
    
    def create_label(self):
        l_i = self.vm_label_index
        self.vm_label_index += 1
        return f"L{l_i}"
        

#    @add_indent
    @surround_with_tags(tag_text='class')
    def CompileClass(self):
        self.symbol_table = symbolTable()
        self.process_token('class')

        self.tokenizer.symbol_category = 'class'
        self.tokenizer.symbol_usage = 'declared'
        self.tokenizer.symbol_index = None
        self.current_class_name = self.tokenizer.current_token
        self.process_token_type("identifier")
        self.process_token("{")
        self.tokenizer.symbol_usage = 'used'

        while True:        
            if self.tokenizer.current_token in ('static','field'):
                    self.tokenizer.symbol_usage = 'declared'
                    self.CompileClassVarDec()
                    self.tokenizer.symbol_usage = 'used'
                    #self.advance_tokenizer()
                    print("classVarDec compiled")

            else:
                break

        #self.advance_tokenizer()
        while True:
            if self.tokenizer.current_token in ('constructor', 'function', 'method'):
                self.symbol_table_subr = self.symbol_table.createSubrTable()
                self.CompileSubroutine()
                del self.symbol_table_subr
                #move up to parent and delete object
                print("Subroutine compiled")
            else:
                break
        #self.advance_tokenizer()

        #expect closing curly bracket
        self.process_token("}")
        
        print("compiling finished")
        self.advance_tokenizer()
         
    @add_indent
    @surround_with_tags(tag_text='classVarDec')
    def CompileClassVarDec(self):
        previous_category = self.tokenizer.symbol_category
        self.tokenizer.symbol_category = self.tokenizer.current_token
        self.process_token(self.tokenizer.current_token)
        
        type = self.compileType()

        while True:
            var_name = self.tokenizer.current_token
            self.symbol_table.define(var_name,type,kind=self.tokenizer.symbol_category)
            self.tokenizer.symbol_index = self.symbol_table.indexOf(var_name)

            self.process_token_type("identifier")#classVarName

            if self.tokenizer.current_token == ',':
                self.process_token(self.tokenizer.current_token)
            else:
                break
            
        ##expect semicolon
        
        self.process_token(";")
        

    @add_indent
    @surround_with_tags(tag_text='subroutineDec')
    def CompileSubroutine(self):
        previous_category = self.tokenizer.symbol_category
        self.tokenizer.symbol_category = 'subroutine'
        if self.tokenizer.current_token in ('constructor','function','method'):
            func_type = self.tokenizer.current_token
            self.process_token(self.tokenizer.current_token)

        self.compileType()
        
        token_type = self.tokenizer.tokenType()
        self.tokenizer.symbol_usage = 'declared'
        self.tokenizer.symbol_index = None
        if token_type == "IDENTIFIER": #subroutineName
            subr_name = self.tokenizer.current_token
            self.process_token_type("identifier")
            
        else:
            raise Exception("Jack Syntax Error")
        
        token_type = self.tokenizer.tokenType()
        self.process_token("(")

        if func_type == "method":
            self.symbol_table_subr.define(name="this",type="class",kind='arg') ## arg 0 is this in methods
        
        self.compileParameterList()
        token_type = self.tokenizer.tokenType()
        self.process_token(")")



        #subroutineBody
        self.tokenizer.symbol_usage = 'used'
        self.indent += '  '
        self.output_file.write(f"{self.indent}<subroutineBody>\n")

        self.process_token("{")

        total_var_count = 0
        while True:
            if self.tokenizer.current_token == "var":
                self.tokenizer.symbol_usage = 'declared'
                total_var_count += self.compileVarDec()
                print("VarDec compiled")
                self.tokenizer.symbol_usage = 'used'
            else:
                break
        self.vm_writer.writeFunction(name=f"{self.current_class_name}.{subr_name}",nvars=total_var_count)
        if func_type == 'constructor':
            n_field_vars = sum((1 for v in self.symbol_table._symbolTable.values() if v["kind"]=='field'))
            self.vm_writer.writePush("constant", n_field_vars)
            self.vm_writer.writeCall("Memory.alloc", 1)
            self.vm_writer.writePop("pointer", 0)
        elif func_type == 'method':
            self.vm_writer.writePush("argument", 0)
            self.vm_writer.writePop("pointer", 0) #align this

        self.compileStatements()
        
        self.process_token("}")
        
        
        self.output_file.write(f"{self.indent}</subroutineBody>\n")
        self.indent = self.indent[:-2]
        #self.advance_tokenizer()
        self.tokenizer.symbol_category = previous_category
        
    @add_indent
    @surround_with_tags(tag_text='parameterList')
    def compileParameterList(self):
        if self.tokenizer.current_token == ')':
            return
        while True:
            type = self.compileType()
            var_name = self.tokenizer.current_token
            self.symbol_table_subr.define(var_name,type,'arg')
            self.tokenizer.symbol_category = self.symbol_table_subr.kindOf(var_name)
            self.tokenizer.symbol_index = self.symbol_table_subr.indexOf(var_name)
            self.process_token_type("identifier")
            if self.tokenizer.current_token == ',':
                self.process_token(self.tokenizer.current_token)
            else:
                #self.advance_tokenizer() #reach ')'
                break

    @add_indent
    @surround_with_tags(tag_text='varDec')
    def compileVarDec(self):
        previous_category = self.tokenizer.symbol_category
        #triggered by keyword
        kind = self.tokenizer.current_token
        self.tokenizer.symbol_category = kind
        self.process_token("var")
        type = self.compileType()
        var_count = 1
        while True:
            var_name = self.tokenizer.current_token
            self.symbol_table_subr.define(var_name,type,kind=kind)
            self.tokenizer.symbol_index = self.symbol_table_subr.indexOf(var_name)
            self.process_token_type("identifier")#varname
            if self.tokenizer.current_token == ',':
                self.process_token(self.tokenizer.current_token)
                var_count += 1
            else:
                break

        self.process_token(";")
        self.tokenizer.symbol_category = previous_category
        return var_count
        

    @add_indent
    @surround_with_tags(tag_text='statements')
    def compileStatements(self):
        previous_usage = self.tokenizer.symbol_usage 
        self.tokenizer.symbol_usage = 'used'
        while True:
            token_type = self.tokenizer.tokenType()
            if token_type == "KEYWORD":
                self.tokenizer.keyWord()
                if self.tokenizer.current_token_text == 'let':
                    self.compileLet()
                elif self.tokenizer.current_token_text == 'if':
                    self.compileIf()
                elif self.tokenizer.current_token_text == 'while':
                    self.compileWhile()
                elif self.tokenizer.current_token_text == 'do':
                    self.compileDo()
                elif self.tokenizer.current_token_text == 'return':
                    self.compileReturn()
                else:
                    break
            else:
                break
        self.tokenizer.symbol_usage = previous_usage

    @add_indent
    @surround_with_tags(tag_text='doStatement')
    def compileDo(self):
        self.process_token("do")
        #subroutine call
        self.CompileTermUndec()
        self.vm_writer.writePop("temp", 0)
        self.process_token(";")
        
    @add_indent
    @surround_with_tags(tag_text='letStatement')
    def compileLet(self):
        self.process_token("let")
        var_name = self.tokenizer.current_token
        self.tokenizer.symbol_category = self.symbol_table_subr.kindOf(var_name)
        self.tokenizer.symbol_index =  self.symbol_table_subr.indexOf(var_name)
        var_kind = self.tokenizer.symbol_category
        var_index = self.tokenizer.symbol_index
        self.process_token_type("identifier")
        var_type = self.symbol_table_subr.typeOf(var_name)
        left_indexing = False
        if self.tokenizer.current_token == '[': 
        #array
            left_indexing = True
            self.process_token(self.tokenizer.current_token)
            self.vm_writer.writePush(self.vm_kind_map[var_kind], var_index)
            self.CompileExpression() # pushes expression
            self.vm_writer.writeArithmetic("add")
            token_type = self.tokenizer.tokenType()
            self.process_token("]")
        
        self.process_token("=")
        # breakpoint()()
        self.CompileExpression()
        if not left_indexing:
            self.vm_writer.writePop(segment=self.vm_kind_map[var_kind],index=var_index)
        else:
            #save right side of expr
            self.vm_writer.writePop("temp", 0)
            # align this with indexed array position
            self.vm_writer.writePop("pointer", 1)
            
            self.vm_writer.writePush("temp", 0)
            self.vm_writer.writePop("that", 0)
        self.process_token(";")

    @add_indent
    @surround_with_tags(tag_text='whileStatement')
    def compileWhile(self):
        l1 = self.create_label()
        l2 = self.create_label()

        self.process_token("while")
        self.process_token("(")

        self.vm_writer.writeLabel(l1)

        self.CompileExpression()
        self.vm_writer.writeArithmetic("not")
        self.vm_writer.writeIf(l2) #if expression not true, jump to end
        self.process_token(")")
        self.process_token("{")
        self.compileStatements()
        self.process_token("}")
        self.vm_writer.writeGoto(l1)
        self.vm_writer.writeLabel(l2)

    @add_indent
    @surround_with_tags(tag_text='returnStatement')
    def compileReturn(self):
        self.process_token("return")

        token_type = self.tokenizer.tokenType()
        if self.tokenizer.current_token != ';':
            self.CompileExpression()
        else:
            self.vm_writer.writePush("constant", 0)
        self.vm_writer.writeReturn()
        self.process_token(";")

    @add_indent
    @surround_with_tags(tag_text='ifStatement')
    def compileIf(self):

        l1 = self.create_label()
        l2 = self.create_label()
        self.process_token("if")

        #symbol symbol symbol statements symbol
        self.process_token("(")
        self.CompileExpression()

        self.vm_writer.writeArithmetic("not")
        self.vm_writer.writeIf(label=l1)
        self.process_token(")")
        self.process_token("{")
        self.compileStatements()
        self.vm_writer.writeGoto(label=l2)
        self.process_token("}")
        
        #optional 'else'
        
        self.vm_writer.writeLabel(l1)
        if self.tokenizer.current_token == 'else':
            self.process_token(self.tokenizer.current_token)
            self.process_token("{")
            self.compileStatements()
            self.process_token("}")
        self.vm_writer.writeLabel(l2)
    @add_indent
    @surround_with_tags(tag_text='expression')
    def CompileExpression(self):
        self.CompileTerm()
        while True:
            token_type = self.tokenizer.tokenType()
            # breakpoint()()
            if token_type == "SYMBOL":
                if self.tokenizer.current_token in ('+','-','*','/','&','|','<','>','='):
                    operator = self.tokenizer.current_token
                    self.process_token(self.tokenizer.current_token)
                    self.CompileTerm()
                     # TODO for assigning using equal something has to be popped (but assigning is not part of expression! (see let statement))
                    # TODO * and / (function calls?)
                    if operator in self.vm_op_map:
                        vm_command = self.vm_op_map[operator]
                        self.vm_writer.writeArithmetic(vm_command)
                    elif operator == '/':
                        self.vm_writer.writeCall('Math.divide',2)
                    elif operator == '*':
                        self.vm_writer.writeCall('Math.multiply',2)
                else:
                    break

    #@add_indent
    #@surround_with_tags(tag_text='term')
    def CompileTermUndec(self):
        previous_usage = self.tokenizer.symbol_usage
        self.tokenizer.symbol_usage = 'used'
        token_type = self.tokenizer.tokenType()
        if token_type == "IDENTIFIER":
            # TODO
            #if name in symbol list then var_name
            # TODO implement previous token writing
            self.tokenizer.hasMoreTokens() # advance next token
            # if '.' or '(': subroutine call 
            if self.tokenizer.next_token in ('.','('): # we are in subroutine
                if self.tokenizer.next_token == '.':
                    #previous identifier kind is subroutine name
                    #class_name or var_name
                    var_kind = self.symbol_table_subr.kindOf(self.tokenizer.current_token)
                    self.tokenizer.symbol_index = self.symbol_table_subr.indexOf(self.tokenizer.current_token) if var_kind else None
                    # if var_kind is None, it's a function and the whole func has to be called
                    # TODO do I define class types?
                    if var_kind:
                        self.vm_writer.writePush(self.vm_kind_map[var_kind],self.tokenizer.symbol_index)
                        class_name = self.symbol_table_subr.typeOf(self.tokenizer.current_token)
                        self.tokenizer.symbol_category = var_kind
                        nargs_offset = 1
                    else:
                        self.tokenizer.symbol_category = 'class'
                        class_name = self.tokenizer.current_token
                        nargs_offset = 0

                elif self.tokenizer.next_token == '(':
                    # method calls don't require object_name they operate on
                    self.vm_writer.writePush("pointer", 0)

                    ##you have to add it to the args!


                    nargs_offset = 1
                    class_name = self.current_class_name
                    func_name = self.tokenizer.current_token
                    self.tokenizer.symbol_category = 'subroutine'
                    self.tokenizer.symbol_index = None #indexof or none
                # process manually
                self.write_tags2(tag='identifier',text=self.tokenizer.current_token) #TODO fix

                self.tokenizer.advance()
                if self.tokenizer.next_token == '.': #change to self.tokenizer.current_token?
                    self.process_token(self.tokenizer.current_token) #consume '.'
                # we have a subroutine in any case (TODO check)
                    self.tokenizer.symbol_category = 'subroutine'
                    func_name = self.tokenizer.current_token
                    self.process_token_type("identifier")

                self.process_token("(")
                expr_count = self.CompileExpressionList() #pushes all the args to the stack
                self.process_token(")")
                if func_name:
                    if class_name:
                        self.vm_writer.writeCall(name=f"{class_name}.{func_name}",nargs=expr_count+nargs_offset)

            # TODO fix
            elif self.tokenizer.next_token in (',',';'): # TODO what category is that? try push
                self.tokenizer.symbol_category = self.symbol_table_subr.kindOf(self.tokenizer.current_token)
                self.tokenizer.symbol_index = self.symbol_table_subr.indexOf(self.tokenizer.current_token)
                self.vm_writer.writePush(self.vm_kind_map[self.tokenizer.symbol_category],self.tokenizer.symbol_index)
                self.write_tags2(tag='identifier',text=self.tokenizer.current_token) #TODO fix
                self.tokenizer.advance()

            elif self.tokenizer.next_token == '[': #array
                self.tokenizer.symbol_category = self.symbol_table_subr.kindOf(self.tokenizer.current_token)
                self.tokenizer.symbol_index = self.symbol_table_subr.indexOf(self.tokenizer.current_token)
                self.vm_writer.writePush(self.vm_kind_map[self.tokenizer.symbol_category],self.tokenizer.symbol_index) # I had that already?
                self.write_tags2(tag='identifier',text=self.tokenizer.current_token) #TODO fix
                self.tokenizer.advance()
                self.process_token(self.tokenizer.current_token)
                self.CompileExpression()    
                self.process_token("]")
                self.vm_writer.writeArithmetic("add")
                self.vm_writer.writePop("pointer", 1)
                self.vm_writer.writePush("that", 0)
            else:
                self.tokenizer.symbol_category = self.symbol_table_subr.kindOf(self.tokenizer.current_token)
                self.tokenizer.symbol_index = self.symbol_table_subr.indexOf(self.tokenizer.current_token)
                self.vm_writer.writePush(self.vm_kind_map[self.tokenizer.symbol_category],self.tokenizer.symbol_index)
                self.write_tags2(tag='identifier',text=self.tokenizer.current_token) #TODO fix
                self.tokenizer.advance()
        elif token_type == "INT_CONST":
            self.vm_writer.writePush("constant",self.tokenizer.current_token)
            self.process_token(self.tokenizer.current_token)
            # vmwriter push constant
        elif token_type == "STRING_CONST": # evaluate expression and push value on stack
            self.vm_writer.writePush("constant", len(self.tokenizer.current_token))
            self.vm_writer.writeCall("String.new", 1) #return object to stack. How to fetch it?
            for char in self.tokenizer.current_token:
                self.vm_writer.writePush("constant", ord(char))
                self.vm_writer.writeCall("String.appendChar", 2)
            self.process_token(self.tokenizer.current_token)
        elif token_type == "KEYWORD":
            if self.tokenizer.current_token == 'true': # -1
                self.vm_writer.writePush("constant", 1)
                self.vm_writer.writeArithmetic("neg")
            elif self.tokenizer.current_token in ('false','null'): # 0
                self.vm_writer.writePush("constant", 0)
            elif self.tokenizer.current_token == 'this':
                self.vm_writer.writePush("pointer", 0)
            self.process_token(self.tokenizer.current_token)
            
        
        elif token_type == "SYMBOL":
            if self.tokenizer.current_token == '(':
                self.process_token(self.tokenizer.current_token)
                self.CompileExpression()
                self.process_token(")")
            #unary op and term
            elif self.tokenizer.current_token in ('-','~'):
                unary_op = self.tokenizer.current_token
                self.process_token(self.tokenizer.current_token)
                self.CompileTerm()
                self.vm_writer.writeArithmetic("neg") if unary_op == '-' else self.vm_writer.writeArithmetic("not")
        self.tokenizer.symbol_usage = previous_usage

    CompileTerm = add_indent(surround_with_tags(tag_text='term')(CompileTermUndec))

    @add_indent
    @surround_with_tags(tag_text='expressionList')
    def CompileExpressionList(self):
        expr_count = 0
        if self.tokenizer.current_token != ')':
            while True:
                self.CompileExpression()
                expr_count += 1
                if self.tokenizer.current_token == ',':
                    self.process_token(",")
                else:
                    break
        return expr_count
    
    def compileType(self):
        token_type = self.tokenizer.tokenType()
        type = self.tokenizer.current_token
        if self.tokenizer.current_token in ('int','char', 'boolean','void'):
            self.process_token(self.tokenizer.current_token)
        elif token_type == "IDENTIFIER": #className
            previous_category = self.tokenizer.symbol_category
            self.tokenizer.symbol_category = 'class'
            self.tokenizer.symbol_index = None
            self.process_token_type("identifier")
            self.tokenizer.symbol_category = previous_category
        else:
            raise Exception("Jack Syntax Error")
        return type

    def close(self):
        self.output_file.close()

class symbolTable:
    #use list of tuples
    # TODO add child_item
    def __init__(self,parent=None):
        self._symbolTable = {}
        self.next_field_index = 0
        self.next_static_index = 0
        self.next_var_index = 0
        self.next_arg_index = 0
        self.parent = parent

    def createSubrTable(self):
        if self.parent is None:
            res = symbolTable(parent=self)
            print("Subroutine symbol table created")
            return res
        else:
            print("Unable to create child item from subroutine level")

    def moveScopeUp(self):
        # TODO doesnt delete old object 
        self = self.parent


    def define(self,name,type,kind):
        if kind == 'field':
            index = self.next_field_index
            self.next_field_index += 1
        if kind == 'static':
            index = self.next_static_index
            self.next_static_index += 1
        if kind == 'var':
            index = self.next_var_index
            self.next_var_index += 1
        if kind == 'arg':
            index = self.next_arg_index
            self.next_arg_index += 1
        row = {"kind":kind,"type":type,"index":index}
        self._symbolTable[name] = row

    def varCount(self,kind):
        if kind == 'field':
            return self.field_index
        if kind == 'static':
            return self.static_index
        if kind == 'var':
            return self.var_index
        if kind == 'arg':
            return self.arg_index
        
    def _searchRow(self,name):
        node = self
        while node is not None:
            if name in node._symbolTable:
                return node._symbolTable[name]
            node = node.parent
        print(f"'{name}' is not defined in any scope")
        return None

    def kindOf(self,name):
        row = self._searchRow(name)
        if not row:
            return None
        return self._searchRow(name)["kind"]
    
    def typeOf(self,name):
        return self._searchRow(name)["type"]

    def indexOf(self,name):
        return self._searchRow(name)["index"]

class VMWriter:
    def __init__(self,out_file_path):
        with open(out_file_path,'w') as f:
            pass
        self.out_file_path = out_file_path
        self.out_file = open(out_file_path,'a')

    def writePush(self,segment,index):
        self.out_file.write(f"push {segment} {index}\n")

    def writePop(self,segment,index):
        self.out_file.write(f"pop {segment} {index}\n")

    def writeArithmetic(self,command):
        self.out_file.write(f"{command}\n")

    def writeLabel(self, label):
        self.out_file.write(f"label {label}\n")

    def writeGoto(self, label):
        self.out_file.write(f"goto {label}\n")

    def writeIf(self, label):
        self.out_file.write(f"if-goto {label}\n")

    def writeCall(self,name, nargs):
        self.out_file.write(f"call {name} {nargs}\n")

    def writeFunction(self, name, nvars):
        self.out_file.write(f"function {name} {nvars}\n")

    def writeReturn(self):
        self.out_file.write(f"return\n")

    def close(self):
        self.out_file.close()