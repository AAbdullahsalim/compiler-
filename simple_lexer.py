import csv
import sys

class TableDrivenLexer:
    def __init__(self, table_path):
       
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
        
        self.table = {}
        self.accepting_states = {}
        self.load_table(table_path)

    def load_table(self, path):
        """Builds transition dictionary from your CSV"""
        try:
            
            with open(path, mode='r', encoding='utf-8-sig') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    state_id = row['State'].strip()
                    self.table[state_id] = row
                    if row['Token Accepted'] and row['Token Accepted'] != '-':
                        self.accepting_states[state_id] = row['Token Accepted']
        except FileNotFoundError:
            print(f"Error: File '{path}' not found.")
            sys.exit(1)

    def get_category(self, char):
        """Maps character to CSV column headers"""
        if char is None: return 'Other'
        if char.isalpha(): return 'Letter'
        if char.isdigit(): return 'Digit'
        if char == '_': return '_'
        if char == '=': return '='
        if char == '+': return '+'
        if char == '-': return '-'
        if char == ':': return ':'
        if char == '"': return '"' 
        if char == '.': return '.'
        if char in 'Ee': return 'E/e'
        return 'Other'

    def tokenize(self, text):
        """Core scanner logic using the Transition Table"""
        pos = 0
        tokens = []
        errors = []

        while pos < len(text):
            
            if text[pos].isspace():
                pos += 1
                continue

          
            if text.startswith("input->", pos):
                tokens.append(("KEYWORD", "input->"))
                pos += 7
                continue
            if text.startswith("output<-", pos):
                tokens.append(("KEYWORD", "output<-"))
                pos += 8
                continue

            state = 'S'
            lexeme = ""
            current_pos = pos
            
        
            while current_pos < len(text):
                char = text[current_pos]
                cat = self.get_category(char)
                
                next_state = self.table[state].get(cat, '-')

                if next_state == '-' or next_state == 'Error':
                    break
                
                # Handle Retraction (*)
                if '*' in next_state:
                    state = next_state.replace('*', '')
                    break 

                state = next_state
                lexeme += char
                current_pos += 1

            if state in self.accepting_states:
                token_type = self.accepting_states[state]
                
                
                if token_type == "Check Keyword":
                    if lexeme in self.keywords:
                        token_type = "KEYWORD"
                    elif '_' in lexeme:
                        token_type = "IDENTIFIER"
                    else:
                        errors.append(f"Error: '{lexeme}' lacks underscore or isn't a keyword")
                        token_type = "ERROR"
                
                if token_type != "ERROR":
                    tokens.append((token_type, lexeme))
                pos = current_pos
            else:
                errors.append(f"Lexical Error: Unexpected character '{text[pos]}'")
                pos += 1

        return tokens, errors

def main():
   
    csv_file = "Scanner Transition Table and Logic (1).xlsx - Scanner Transition Table and Lo.csv"
    
    test_code = """Adadi Marqazi ()
{
Adadi _num = 10 ::
Ashriya num_ = -10.5E+12 ::
Harf cou_se = "c" ::
Agar ( _flag )
output<- "Ok" ::
Wapas 0 ::
}"""

    lexer = TableDrivenLexer(csv_file)
    tokens, errors = lexer.tokenize(test_code)

    print("=" * 30)
    print("TOKEN OUTPUT")
    print("=" * 30)
    for t_type, lex in tokens:
        print(f"<{t_type}, {lex}>")

    if errors:
        print("\nERRORS FOUND:")
        for err in errors:
            print(err)

if __name__ == "__main__":
    main()