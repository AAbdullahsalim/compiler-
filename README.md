# Lexical Analyzer - Compiler Construction Phase 1

## Overview
This is a **table-driven lexical analyzer (scanner)** implemented in Python for the Compiler Construction course. It tokenizes source code based on a Finite Automaton (FA) diagram.

## Features
✅ **Table-Driven Approach**: Uses transition table based on FA diagram
✅ **Retract Mechanism**: Handles lookahead characters with proper retraction
✅ **Keyword Lookup**: Distinguishes between identifiers and 60+ keywords
✅ **Error Handling**: Comprehensive error detection and reporting
✅ **Line Tracking**: Reports line numbers for tokens and errors
✅ **Custom Data Structures**: Implements without built-in advanced data structures

## Token Categories

### 1. **Identifiers**
- Must start with letter or underscore
- **Must contain at least one underscore**
- Examples: `_num`, `num_`, `cou_se`, `n_umber`

### 2. **Numbers**
- **Integers**: `10`, `42`, `100`
- **Signed**: `+5`, `-10`
- **Floating Point**: `3.14`, `-10.5`
- **Exponential**: `-10.5E+12`, `+9.3E-5`

### 3. **Keywords** (60+ keywords including)
```
Adadi, Ashriya, Harf, Matn, Mantiqi, Agar, Wagarna, Wapas
asm, auto, break, case, catch, class, const, continue, default
delete, do, double, enum, extern, for, goto, if, inline, long
mutable, namespace, new, operator, private, protected, public
register, return, short, signed, sizeof, static, struct, switch
template, this, throw, try, typedef, union, unsigned, using
virtual, void, volatile, while, True, False
input->, output<-, Marqazi, Khali, dost
```

### 4. **Operators**
```
<, >, <>, :=, ==, +, -, ++, +=, <=, >=
%, ||, &&, !=, *, /, <<, >>
```

### 5. **Punctuation**
```
[, ], {, }, (, ), ::
```

## File Structure
```
compiler/
├── scanner.py              # Main scanner implementation
├── lexical_analyzer.py     # Alternative implementation
├── sample_input.txt        # Sample test input
├── CC_assignment_1.pdf     # Assignment specification
├── fA.jpeg                 # Finite Automaton diagram
└── README.md              # This file
```

## Installation
No external dependencies required! Uses only Python standard library.

```bash
# Requires Python 3.6+
python --version
```

## Usage

### Method 1: Command Line
```bash
# Tokenize a file and save output
python scanner.py input.txt output.txt

# Tokenize a file and print to console
python scanner.py input.txt
```

### Method 2: Interactive Test
```bash
# Run built-in test with sample code
python scanner.py
```

### Method 3: Use as Module
```python
from scanner import Scanner

# Create scanner instance
scanner = Scanner()

# Tokenize text directly
code = """
Adadi _num = 10 ::
"""
tokens = scanner.tokenize(code)

# Print tokens
for token_type, lexeme, line_no in tokens:
    print(f"<{token_type}, {lexeme}>")

# Or tokenize a file
scanner.tokenize_file('input.txt', 'output.txt')
```

## How It Works

### 1. **Table-Driven Algorithm**
```
1. Start in state 'S'
2. Read next character from input
3. Look up transition: table[current_state][character_class]
4. If transition exists: move to next state
5. If no transition: check if current state is accepting
6. If accepting: finalize token and return
7. If not: report lexical error
8. Repeat until end of input
```

### 2. **Retract Mechanism**
States marked with `*` (asterisk) in the FA diagram require retraction:
- States: 11, 16, 19, 27, 28, 30, 33, 38
- When reached, the scanner has read one character too far
- The file pointer moves back by 1 position
- Last character is removed from lexeme

Example:
```
Input: "123abc"
- Reads "123a"
- Reaches state 26 (number accepting)
- Retracts to exclude 'a'
- Returns token: <NUMBER, 123>
- Next read starts with 'a'
```

### 3. **Keyword Lookup**
When state 38 is reached (identifier/keyword state):
1. Check if lexeme is in keyword list
2. If yes: return `<KEYWORD, lexeme>`
3. If no: check for underscore
   - Has underscore: return `<IDENTIFIER, lexeme>`
   - No underscore: return `ERROR` (identifiers must have underscore)

### 4. **Character Classification**
Input characters are classified into classes:
- `letter`: a-z, A-Z
- `digit`: 0-9
- `_`: underscore
- Specific operators: `+`, `-`, `*`, `/`, `<`, `>`, `=`, etc.
- `whitespace`: space, tab
- `newline`: \n, \r

## Example Output

### Input:
```
Adadi _num = 10 ::
Agar ( _flag )
output<- "Ok" ::
```

### Output:
```
<KEYWORD, Adadi>
<IDENTIFIER, _num>
<OPERATOR, =>
<NUMBER, 10>
<PUNCTUATION, ::>
<KEYWORD, Agar>
<PUNCTUATION, (>
<IDENTIFIER, _flag>
<PUNCTUATION, )>
<KEYWORD, output<->
<ERROR, Invalid character '"'>
<IDENTIFIER, Ok>
<ERROR, Invalid character '"'>
<PUNCTUATION, ::>
```

## Transition Table Structure

The transition table is a nested dictionary:
```python
{
    'S': {                    # Start state
        'letter': 2,          # If letter, go to state 2
        '_': 37,              # If underscore, go to state 37
        'digit': 23,          # If digit, go to state 23
        '+': 20,              # If +, go to state 20
        # ... more transitions
    },
    2: {                      # State 2 (after letter)
        'letter': 2,          # Stay in state 2
        'digit': 2,           # Stay in state 2
        '_': 7,               # Go to state 7 (identifier with _)
    },
    # ... more states
}
```

## State Meanings

| State | Description | Accepting? | Retract? |
|-------|-------------|------------|----------|
| S | Start state | No | No |
| 2 | Building word (letter/digit) | No | No |
| 7 | Identifier with underscore | Yes | No |
| 8 | Operator `*` | Yes | No |
| 11 | Operator `&&` or `\|\|` | Yes | Yes |
| 23 | Integer number | No | No |
| 26 | Complete integer | Yes | No |
| 32 | Floating point | Yes | No |
| 35 | Exponential number | Yes | No |
| 38 | Word (identifier or keyword) | Yes | Yes |

## Error Handling

The scanner detects and reports:
1. **Invalid characters**: Characters not in the language
2. **Incomplete tokens**: EOF reached mid-token
3. **Invalid identifiers**: Identifiers without underscore
4. **Unexpected characters**: Characters that break the current token pattern

Errors include line numbers for easy debugging.

## Testing

### Run Test Suite
```bash
python scanner.py
```

### Test with Sample Input
```bash
python scanner.py sample_input.txt output.txt
```

### Create Custom Test
```python
test_code = """
Adadi _x = 5 ::
Ashriya _y = 3.14 ::
"""

scanner = Scanner()
tokens = scanner.tokenize(test_code)

for token in tokens:
    print(token)
```

## Assignment Requirements Met

✅ **Part 1**: Regular definitions for each category (see PDF)
✅ **Part 2**: Single transition diagram processing all categories (see fA.jpeg)
✅ **Part 3**: Table-driven implementation (this code)
✅ **No built-in data structures**: Uses basic Python dict and list only
✅ **Token file output**: Generates proper token list
✅ **Error list**: Reports all lexical errors with line numbers

## Implementation Details

### Key Functions

#### `get_next_token()`
Main tokenization logic:
- Skips whitespace
- Reads characters one by one
- Looks up transitions in table
- Handles accepting states
- Returns token tuple

#### `finalize_token()`
Processes accepting states:
- Handles retraction for lookahead states
- Performs keyword lookup
- Validates identifiers
- Returns formatted token

#### `classify_char()`
Maps characters to classes:
- Groups similar characters
- Returns class name for table lookup

#### `tokenize_file()`
File I/O handler:
- Reads input file
- Tokenizes content
- Writes output file
- Displays statistics

## Limitations & Future Work

Current limitations:
- String literals are not fully supported (would need additional states)
- Comments are not handled (would need comment states)
- Multi-character keywords like `input->` need special handling

Future enhancements:
- Add string literal support
- Implement comment handling
- Add symbol table generation
- Optimize transition table lookup

## Authors
Compiler Construction Course - Phase 1 Assignment

## License
Educational use only

## References
- Course Assignment PDF: CC_assignment_1.pdf
- FA Diagram: fA.jpeg
- Transition Table: Scanner Transition Table and Logic.xlsx
