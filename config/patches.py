# Tokyo Xtreme Racer Zero: where the port changes the game's code (the AntStation Toolkit's tools/eec.py).
# Address -> C at entry or after an instruction. HOOKS are the prototypes (gen/funcs.h). Each
# hook is documented where game/hooks.c defines it.
PATCH_ENTRY = {
    0x10cbc0: 'if (hook_tty_write(c)) return;',     # write(fd 1/2) over DECI2 -> our log
    0x143370: 'if (hook_movie_start(c)) return;',   # movie decode thread -> native PSS player
}
PATCH_AFTER = {
    # Engine limit and divisor [verified: evidence/dis_15e910.txt, Nichita (Voccccc), wear-and-parts.md §3].
    0x15e91c: 'hook_no_engine_wear(c);',
    # Four tire divisors [verified: evidence/dis_15e910.txt, Nichita (Voccccc), wear-and-parts.md §3].
    0x15e96c: 'hook_no_tire_wear(c);',
    0x15e9b8: 'hook_no_tire_wear(c);',
    0x15ea04: 'hook_no_tire_wear(c);',
    0x15ea50: 'hook_no_tire_wear(c);',
    # Shop progress loads [verified: evidence/dis_212600.txt, Nichita (Voccccc), wear-and-parts.md §2].
    0x21265c: 'hook_all_parts(c);',
    0x21268c: 'hook_all_parts(c);',
    0x2126bc: 'hook_all_parts(c);',
    0x2126ec: 'hook_all_parts(c);',
    0x21271c: 'hook_all_parts(c);',
    0x21274c: 'hook_all_parts(c);',
    0x21277c: 'hook_all_parts(c);',
    0x2127ac: 'hook_all_parts(c);',
    0x2127dc: 'hook_all_parts(c);',
    0x21280c: 'hook_all_parts(c);',
    0x21283c: 'hook_all_parts(c);',
    0x21286c: 'hook_all_parts(c);',
    0x21289c: 'hook_all_parts(c);',
    0x2128cc: 'hook_all_parts(c);',
    0x2128fc: 'hook_all_parts(c);',
    0x21292c: 'hook_all_parts(c);',
}
HOOKS = [
    'int hook_tty_write(CPU *c);',
    'int hook_movie_start(CPU *c);',
    'void hook_no_engine_wear(CPU *c);',
    'void hook_no_tire_wear(CPU *c);',
    'void hook_all_parts(CPU *c);',
]
# The ELF's one code+data section has no name: EE code stops here, then VU micro code and data
# follow [verified: disassembly, DESIGN.md "Translator"].
CODE_END = 0x25ca48
