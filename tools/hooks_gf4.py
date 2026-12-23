"""Hook points of Geneforge 4.exe (Steam build) for gen_hooks.py. The text routines are those of Avernum 5."""
PATTERNS = [
    ('draw_text', 0x464a60, 0x464bd8),   # up to the font selection and the line height
    ('text_width', 0x464910, 0x464970),
    ('draw_line', 0x465610, 0x465678),
    ('blit', 0x4268f0, 0x426990),        # blit to the main surface: clip rectangle and offset
    ('tok_count', 0x457620, 0x457690),   # script token estimate: byte classes
    ('sprintf', 0x46981f, 0x469879),     # the exe's own sprintf
]
VALUES = [
    ('draw_text', 'draw_text', 'start', 0x464a60),
    ('text_width', 'text_width', 'start', 0x464910),
    ('draw_line', 'draw_line', 'start', 0x465610),
    ('main_surf', 'draw_text', 'abs', 0x559194),
    ('ofs_x', 'draw_text', 'abs', 0x559414),
    ('ofs_y', 'draw_text', 'abs', 0x559518),
    ('cur_font', 'draw_text', 'abs', 0x55951c),
    ('font14', 'draw_text', 'abs', 0x492fa8),
    ('font15', 'draw_text', 'abs', 0x492640),
    ('font16', 'draw_text', 'abs', 0x492950),
    ('font24', 'draw_text', 'abs', 0x492c60),
    ('font12', 'draw_text', 'abs', 0x492330),
    ('line_h', 'draw_text', 'abs', 0x559410),
    ('pen_x', 'draw_line', 'abs', 0x559520),
    ('pen_y', 'draw_line', 'abs', 0x559524),
    ('charmap', 'draw_line', 'abs', 0x4932c8),
    ('clip', 'blit', 'abs', 0x4acdb8),
    ('blit_ox', 'blit', 'abs', 0x5591a0),
    ('blit_oy', 'blit', 'abs', 0x5591a4),
    ('tok_class', 'tok_count', 'at', 0x457655),
    ('tok_digit', 'tok_count', 'at', 0x45765d),
    ('tok_other', 'tok_count', 'at', 0x457664),
    ('tok_letter', 'tok_count', 'at', 0x457685),
    ('sprintf', 'sprintf', 'start', 0x46981f),
]
