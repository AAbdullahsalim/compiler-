"""
Simple Lexical Analyzer - Compiler Construction Phase 1
Fixed version with proper state handling
"""

class SimpleLexer:
    def __init__(self):
        # Keywords from assignment
        self.keywords = {
            "asm", "Wagarna", "new", "this", "auto", "enum", "operator", "throw",
            "Mantiqi", "explicit", "private", "True", "break", "export", "protected",
            "try", "case", "extern", "public", "typedef", "catch", "False", "register",
            "typeid", "Harf", "Ashriya", "typename", "Adadi", "class", "for", "Wapas",
            "union", "const", "dost", "short", "unsigned", "goto", "signed", "using",
            "continue", "Agar", "sizeof", "virtual", "default", "inline", "static",
            "Khali", "delete", "volatile", "do", "long", "struct", "double", "mutable",
            "switch", "while", "namespace", "template", "Marqazi", "Matn"
        }
        
        # Multi-character operators/punctuation
        self.multi_char_tokens = {
            "input->": "KEYWORD",
            "output<-": "KEYWORD",
            "::": "PUNCTUATION",
            "==": "OPERATOR",
            "!=": "OPERATOR",
            "<=": "OPERATOR",
            ">=": "OPERATOR",
            "<>": "OPERATOR",
            "<<": "OPERATOR",
            ">>": "OPERATOR",
            "++": "OPERATOR",
            "+=": "OPERATOR",
            ":=": "OPERATOR",
            "&&": "OPERATOR",
            "||": "OPERATOR",
        }
        
        self.single_operators = set("+-*/%<>=!")
        self.punctuation = set("[]{}():,;")
        
        self.input_text = ""
        self.pos = 0
        self.line = 1
        self.errors = []
    
    def peek(self, offset=0):
        """Look ahead without consuming"""
        p = self.pos + offset
        return self.input_text[p] if p < len(self.input_text) else None
    
    def advance(self):
        """Consume and return current character"""
        if self.pos < len(self.input_text):
            ch = self.input_text[self.pos]
            self.pos += 1
            if ch == '\n':
                self.line += 1
            return ch
        return None
    
    def skip_whitespace(self):
        """Skip spaces, tabs, newlines"""
        while self.pos < len(self.input_text) and self.input_text[self.pos] in ' \t\n\r':
            if self.input_text[self.pos] == '\n':
                self.line += 1
            self.pos += 1
    
    def read_word(self):
        """Read identifier or keyword"""
        lexeme = ""
        start_line = self.line
        
        # Read letters, digits, underscores
        while self.pos < len(self.input_text):
            ch = self.input_text[self.pos]
            if ch.isalnum() or ch == '_':
                lexeme += ch
                self.pos += 1
            else:
                break
        
        # Check if keyword
        if lexeme in self.keywords:
            return ("KEYWORD", lexeme, start_line)
        
        # Must have underscore for identifier
        if '_' in lexeme:
            return ("IDENTIFIER", lexeme, start_line)
        else:
            self.errors.append(f"Line {start_line}: Identifier '{lexeme}' must contain underscore")
            return ("ERROR", lexeme, start_line)
    
    def read_number(self):
        """Read number (integer, float, exponential)"""
        lexeme = ""
        start_line = self.line
        
        # Optional sign
        if self.peek() in '+-':
            lexeme += self.advance()
        
        # Read digits
        if not (self.peek() and self.peek().isdigit()):
            # Just a sign, return as operator
            return ("OPERATOR", lexeme, start_line)
        
        while self.peek() and self.peek().isdigit():
            lexeme += self.advance()
        
        # Check for decimal point
        if self.peek() == '.' and self.peek(1) and self.peek(1).isdigit():
            lexeme += self.advance()  # consume '.'
            while self.peek() and self.peek().isdigit():
                lexeme += self.advance()
        
        # Check for exponent
        if self.peek() and self.peek() in 'Ee':
            lexeme += self.advance()  # consume 'E' or 'e'
            if self.peek() and self.peek() in '+-':
                lexeme += self.advance()  # consume sign
            if self.peek() and self.peek().isdigit():
                while self.peek() and self.peek().isdigit():
                    lexeme += self.advance()
            else:
                self.errors.append(f"Line {start_line}: Invalid exponent in number")
                return ("ERROR", lexeme, start_line)
        
        return ("NUMBER", lexeme, start_line)
    
    def read_operator_or_punct(self):
        """Read operator or punctuation"""
        start_line = self.line
        ch = self.peek()
        
        # Try to match multi-character tokens
        for token_str, token_type in sorted(self.multi_char_tokens.items(), key=lambda x: -len(x[0])):
            if self.input_text[self.pos:self.pos+len(token_str)] == token_str:
                self.pos += len(token_str)
                return (token_type, token_str, start_line)
        
        # Single character tokens
        if ch in self.punctuation:
            self.advance()
            return ("PUNCTUATION", ch, start_line)
        
        if ch in self.single_operators:
            self.advance()
            return ("OPERATOR", ch, start_line)
        
        # Unknown character
        self.advance()
        self.errors.append(f"Line {start_line}: Invalid character '{ch}'")
        return ("ERROR", ch, start_line)
    
    def get_next_token(self):
        """Get next token from input"""
        self.skip_whitespace()
        
        if self.pos >= len(self.input_text):
            return None
        
        ch = self.peek()
        
        # Identifier or keyword
        if ch.isalpha() or ch == '_':
            return self.read_word()
        
        # Number
        if ch.isdigit():
            return self.read_number()
        
        # Signed number or operator
        if ch in '+-':
            # Look ahead to see if it's a number
            next_ch = self.peek(1)
            if next_ch and next_ch.isdigit():
                return self.read_number()
            # Otherwise it's an operator
            return self.read_operator_or_punct()
        
        # Operator or punctuation
        return self.read_operator_or_punct()
    
    def tokenize(self, input_text):
        """Tokenize entire input"""
        self.input_text = input_text
        self.pos = 0
        self.line = 1
        self.errors = []
        tokens = []
        
        while self.pos < len(self.input_text):
            token = self.get_next_token()
            if token:
                tokens.append(token)
        
        return tokens
    
    def tokenize_file(self, input_file, output_file=None):
        """Tokenize a file"""
        try:
            with open(input_file, 'r', encoding='utf-8') as f:
                text = f.read()
            
            tokens = self.tokenize(text)
            
            # Format output
            output_lines = []
            for token_type, lexeme, line_no in tokens:
                if token_type != "ERROR":
                    output_lines.append(f"<{token_type}, {lexeme}>")
            
            # Display results
            print("=" * 70)
            print("LEXICAL ANALYZER OUTPUT")
            print("=" * 70)
            print(f"Input file: {input_file}")
            print(f"Total tokens: {len([t for t in tokens if t[0] != 'ERROR'])}\n")
            
            for line in output_lines:
                print(line)
            
            if self.errors:
                print("\n" + "=" * 70)
                print("ERRORS:")
                print("=" * 70)
                for error in self.errors:
                    print(error)
            
            # Write output
            if output_file:
                with open(output_file, 'w', encoding='utf-8') as f:
                    f.write('\n'.join(output_lines))
                    if self.errors:
                        f.write('\n\n' + '=' * 70 + '\n')
                        f.write('ERRORS:\n')
                        f.write('=' * 70 + '\n')
                        f.write('\n'.join(self.errors))
                print(f"\nOutput saved to: {output_file}")
            
            print("=" * 70)
            return tokens
            
        except FileNotFoundError:
            print(f"Error: File '{input_file}' not found")
            return []


def main():
    """Main function"""
    import sys
    
    # Test code
    test_code = """Adadi Marqazi ()
{
Adadi _num = 10 ::
Ashriya num_ = -10.5E+12 ::
Ashriya n_umber = +9.3 ::
Harf cou_se = "c" ::
Matn course_ = "Compiler Construction" ::
Mantiqi _flag = True ::
Agar ( _flag )
output<- "Ok" ::
Wagarna
input-> _num ::
Wapas 0 ::
}"""
    
    print("=" * 70)
    print("SIMPLE LEXICAL ANALYZER - Compiler Construction Phase 1")
    print("=" * 70)
    
    lexer = SimpleLexer()
    
    if len(sys.argv) > 1:
        # File mode
        input_file = sys.argv[1]
        output_file = sys.argv[2] if len(sys.argv) > 2 else "tokens.txt"
        lexer.tokenize_file(input_file, output_file)
    else:
        # Test mode
        print("\nTest Input Code:")
        print("-" * 70)
        print(test_code)
        print("-" * 70)
        
        tokens = lexer.tokenize(test_code)
        
        print("\nGenerated Tokens:")
        print("-" * 70)
        for token_type, lexeme, line_no in tokens:
            if token_type != "ERROR":
                print(f"<{token_type}, {lexeme}>")
        
        if lexer.errors:
            print("\nErrors Found:")
            print("-" * 70)
            for error in lexer.errors:
                print(error)
        
        print("-" * 70)
        print(f"Total tokens: {len([t for t in tokens if t[0] != 'ERROR'])}")
        print("=" * 70)
        
        print("\nUsage: python simple_lexer.py <input_file> [output_file]")


if __name__ == "__main__":
    main()
