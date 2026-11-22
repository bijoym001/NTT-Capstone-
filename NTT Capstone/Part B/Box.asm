// Box.asm  (K = 50)
// Black box: starts at row 50, 20 rows tall, 48 pixels (3 words) wide.
// Start address = SCREEN + 32*50 = 16384 + 1600 = 17984
// While a key is pressed the box is black; otherwise it is cleared.

(MAIN)
    @KBD
    D=M
    @PRESSED
    D;JNE
    @color
    M=0            // no key -> white
    @PAINT
    0;JMP
(PRESSED)
    @color
    M=-1           // key -> black
(PAINT)
    @17984
    D=A
    @addr
    M=D            // addr = first word of box
    @20
    D=A
    @rows
    M=D            // rows = 20
(ROWLOOP)
    @color
    D=M
    @addr
    A=M
    M=D            // word 1
    A=A+1
    M=D            // word 2
    A=A+1
    M=D            // word 3 (48 px total)
    @32
    D=A
    @addr
    M=D+M          // addr += 32 (next row)
    @rows
    M=M-1
    D=M
    @ROWLOOP
    D;JGT
    @MAIN
    0;JMP
