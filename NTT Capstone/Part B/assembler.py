#!/usr/bin/env python3
"""Hack assembler (nand2tetris). Usage: python assembler.py Prog.asm [Prog.hack]

Extra feature (K mod 3 = 2): print a warning if the same label is
defined more than once.
"""
import sys

COMP = {
    "0": "0101010", "1": "0111111", "-1": "0111010",
    "D": "0001100", "A": "0110000", "!D": "0001101", "!A": "0110001",
    "-D": "0001111", "-A": "0110011", "D+1": "0011111", "A+1": "0110111",
    "D-1": "0001110", "A-1": "0110010", "D+A": "0000010", "D-A": "0010011",
    "A-D": "0000111", "D&A": "0000000", "D|A": "0010101",
    "M": "1110000", "!M": "1110001", "-M": "1110011", "M+1": "1110111",
    "M-1": "1110010", "D+M": "1000010", "D-M": "1010011", "M-D": "1000111",
    "D&M": "1000000", "D|M": "1010101",
}
DEST = {"": "000", "M": "001", "D": "010", "MD": "011",
        "A": "100", "AM": "101", "AD": "110", "AMD": "111"}
JUMP = {"": "000", "JGT": "001", "JEQ": "010", "JGE": "011",
        "JLT": "100", "JNE": "101", "JLE": "110", "JMP": "111"}

SYMBOLS = {"SP": 0, "LCL": 1, "ARG": 2, "THIS": 3, "THAT": 4,
           "SCREEN": 16384, "KBD": 24576}
for i in range(16):
    SYMBOLS["R%d" % i] = i


def clean(line):
    """Remove comments and all whitespace."""
    return line.split("//")[0].replace(" ", "").replace("\t", "").strip()


def first_pass(lines):
    """Remove comments/blank lines, record labels. Returns instruction list."""
    symbols = dict(SYMBOLS)
    instructions = []
    for n, raw in enumerate(lines, start=1):
        line = clean(raw)
        if not line:
            continue
        if line.startswith("(") and line.endswith(")"):
            label = line[1:-1]
            if label in symbols and label not in SYMBOLS:
                print("Warning: line %d: label (%s) is already defined"
                      % (n, label), file=sys.stderr)
            else:
                symbols[label] = len(instructions)
        else:
            instructions.append(line)
    return instructions, symbols


def second_pass(instructions, symbols):
    """Translate each instruction into 16 bits."""
    out = []
    next_var = 16
    for line in instructions:
        if line.startswith("@"):
            name = line[1:]
            if name.isdigit():
                value = int(name)
            else:
                if name not in symbols:
                    symbols[name] = next_var
                    next_var += 1
                value = symbols[name]
            out.append(format(value, "016b"))
        else:
            dest, comp, jump = "", line, ""
            if "=" in comp:
                dest, comp = comp.split("=", 1)
            if ";" in comp:
                comp, jump = comp.split(";", 1)
            out.append("111" + COMP[comp] + DEST[dest] + JUMP[jump])
    return out


def main():
    if len(sys.argv) < 2:
        print("Usage: python assembler.py Prog.asm [Prog.hack]")
        sys.exit(1)
    src = sys.argv[1]
    dst = sys.argv[2] if len(sys.argv) > 2 else src.rsplit(".", 1)[0] + ".hack"
    with open(src) as f:
        lines = f.readlines()
    instructions, symbols = first_pass(lines)
    binary = second_pass(instructions, symbols)
    with open(dst, "w") as f:
        f.write("\n".join(binary) + "\n")
    print("Wrote %d instructions to %s" % (len(binary), dst))


if __name__ == "__main__":
    main()
