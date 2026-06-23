from globals import GLOBALS,CONFIG
from base_events import get_max_digit_number
from sys import platform
from os import get_terminal_size,system
from pygments import highlight
from pygments.lexers import get_lexer_for_filename
from pygments.formatters import Terminal256Formatter

def clear():
    system("clear")

def enter_fullscreen():
    print("\x1b[?1049h",end="",flush=True)

def exit_fullscreen():
    print("\x1b[?1049l",end="",flush=True)

def fill_line(strlen:int,columns_number:int):
    return " " * (columns_number - (strlen % columns_number))

def render():
    columns_number = get_terminal_size().columns
    lines_number = get_terminal_size().lines
    displayed_lines_number = 1 + 1 + (3 + GLOBALS["NUMBER_OF_DIGITS"] + len(GLOBALS["LINE_BUFFER_LEFT"] + GLOBALS["LINE_BUFFER_RIGHT"])) // columns_number
    save_status_char = "\x1b[1;32m~\x1b[0;0m" if GLOBALS["IS_FILE_SAVED"] else "\x1b[1;35m~\x1b[0;0m"
    current_digit_number = get_max_digit_number(GLOBALS["LINE_INDEX"]+1)
    cursor_coordinates = f'\x1b[{1 + (GLOBALS["COLUMN_INDEX"][GLOBALS["LINE_INDEX"]] + GLOBALS["NUMBER_OF_DIGITS"] + 3) // columns_number};{1 + (GLOBALS["COLUMN_INDEX"][GLOBALS["LINE_INDEX"]] + GLOBALS["NUMBER_OF_DIGITS"] + 3) % columns_number}f'
    
    # Gestion du lexer pour les buffers scratch (souvent None)
    lexer = GLOBALS["LEXER"]
    from pygments.lexers import TextLexer
    if lexer is None: lexer = TextLexer()
    
    highlighted_buffer = highlight(GLOBALS["LINE_BUFFER_LEFT"] + GLOBALS["LINE_BUFFER_RIGHT"],lexer,Terminal256Formatter(style=CONFIG["code-color-scheme"]))[:-1]
    
    # Indicateur de buffer
    buffer_type = GLOBALS["BUFFERS"][GLOBALS["CURRENT_BUFFER_INDEX"]].get("TYPE", "FILE")
    buffer_info = f'[{GLOBALS["CURRENT_BUFFER_INDEX"]+1}/{len(GLOBALS["BUFFERS"])}] ({buffer_type}) '
    
    #building the file display buffer
    inf = max(0,GLOBALS["LINE_INDEX"]-((lines_number-displayed_lines_number)//2))
    sup = min(len(GLOBALS["BUFFER"]),GLOBALS["LINE_INDEX"]+((lines_number-displayed_lines_number)//2) + max(0,-GLOBALS["LINE_INDEX"] + ((lines_number-displayed_lines_number)//2)) - 1)

    # current line
    displayed_lines_number += 1 + (3 + GLOBALS["NUMBER_OF_DIGITS"] + len(GLOBALS["BUFFER"][GLOBALS["LINE_INDEX"]])) // columns_number

    top_file_buffer = ""
    for index in range(GLOBALS["LINE_INDEX"]-1,inf-1,-1):
        tmp = 1 + (3 + GLOBALS["NUMBER_OF_DIGITS"] + len(GLOBALS["BUFFER"][index])) // columns_number
        if (displayed_lines_number + tmp) >= lines_number:
            break
        displayed_lines_number += tmp  
        top_file_buffer = f'\x1b[0;33m{index+1}\x1b[0;0m{" " * (GLOBALS["NUMBER_OF_DIGITS"] - get_max_digit_number(index+1))}\x1b[1;34m ~\x1b[0;0m {highlight(GLOBALS["BUFFER"][index],GLOBALS["LEXER"],Terminal256Formatter(style=CONFIG["code-color-scheme"]))[:-1]}{fill_line(len(GLOBALS["BUFFER"][index])+ 3 + GLOBALS["NUMBER_OF_DIGITS"],columns_number)}\n{top_file_buffer}'

    bottom_file_buffer = ""
    for index in range(GLOBALS["LINE_INDEX"]+1,sup):
        tmp = 1 + (3 + GLOBALS["NUMBER_OF_DIGITS"] + len(GLOBALS["BUFFER"][index])) // columns_number
        if (displayed_lines_number + tmp ) >= lines_number:  
            break
        displayed_lines_number += tmp
        bottom_file_buffer += f'\x1b[0;33m{index+1}\x1b[0;0m{" " * (GLOBALS["NUMBER_OF_DIGITS"] - get_max_digit_number(index+1))}\x1b[1;34m ~\x1b[0;0m {highlight(GLOBALS["BUFFER"][index],GLOBALS["LEXER"],Terminal256Formatter(style=CONFIG["code-color-scheme"]))[:-1]}{fill_line(len(GLOBALS["BUFFER"][index])+ 3 + GLOBALS["NUMBER_OF_DIGITS"],columns_number)}\n'

    # bottom_file_buffer += " " * (columns_number * (displayed_lines_number - lines_number) - 1)

    file_highlighted_buffer = f'{top_file_buffer if len(top_file_buffer) > 0 else ""}\x1b[1;31m{GLOBALS["LINE_INDEX"]+1}{" " * (GLOBALS["NUMBER_OF_DIGITS"] - get_max_digit_number(GLOBALS["LINE_INDEX"]+1))} > \x1b[7;39m{GLOBALS["BUFFER"][GLOBALS["LINE_INDEX"]]}\x1b[0;0m{fill_line(len(GLOBALS["BUFFER"][GLOBALS["LINE_INDEX"]])+ 3 + GLOBALS["NUMBER_OF_DIGITS"],columns_number)}\n{bottom_file_buffer}'

    #actual rendering
    header = f'\x1b[0;33m{GLOBALS["LINE_INDEX"]+1}\x1b[0;0m{" " * (GLOBALS["NUMBER_OF_DIGITS"] - current_digit_number)} {save_status_char} \x1b[1;36m{buffer_info}\x1b[0;0m{highlighted_buffer}'
    padding = " " * (max(0, columns_number - (len(buffer_info) + 3 + GLOBALS["NUMBER_OF_DIGITS"] + len(GLOBALS["LINE_BUFFER_LEFT"] + GLOBALS["LINE_BUFFER_RIGHT"]))))
    
    print(f'\x1b[1;1f{header}{padding}\n{"—"*columns_number}\n{file_highlighted_buffer}{" "*(lines_number-displayed_lines_number)*columns_number}{cursor_coordinates}',end="",flush=True)