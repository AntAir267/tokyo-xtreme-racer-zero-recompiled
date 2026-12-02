# Tokyo Xtreme Racer Zero: where the port changes the game's code (ps2box tools/eec.py).
# Address -> C at a function's entry; HOOKS are the prototypes (written into gen/funcs.h); each
# hook is documented where game/hooks.c defines it.
PATCH_ENTRY = {
    0x10cbc0: 'if (hook_tty_write(c)) return;',     # write(fd 1/2) over DECI2 -> our log
    0x143370: 'if (hook_movie_start(c)) return;',   # movie decode thread -> native PSS player
}
HOOKS = [
    'int hook_tty_write(CPU *c);',
    'int hook_movie_start(CPU *c);',
]
# The ELF's one code+data section has no name: EE code stops here, then VU micro code and data
# follow [verified: disassembly, DESIGN.md "Translator"].
CODE_END = 0x25ca48
