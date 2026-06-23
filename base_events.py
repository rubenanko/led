import sys
from globals import GLOBALS

if sys.platform == "win32":
    import msvcrt
else:
    import termios, tty

def initBuffers():
    GLOBALS["LINE_BUFFER_LEFT"] = GLOBALS["BUFFER"][GLOBALS["LINE_INDEX"]][:GLOBALS["COLUMN_INDEX"][GLOBALS["LINE_INDEX"]]]
    GLOBALS["LINE_BUFFER_RIGHT"] = GLOBALS["BUFFER"][GLOBALS["LINE_INDEX"]][GLOBALS["COLUMN_INDEX"][GLOBALS["LINE_INDEX"]]:] 

def save_current_buffer_state():
    if not GLOBALS["BUFFERS"]: return
    idx = GLOBALS["CURRENT_BUFFER_INDEX"]
    state = {
        "FILENAME": GLOBALS["FILENAME"],
        "BUFFER": list(GLOBALS["BUFFER"]),
        "LINE_INDEX": GLOBALS["LINE_INDEX"],
        "COLUMN_INDEX": list(GLOBALS["COLUMN_INDEX"]),
        "NUMBER_OF_DIGITS": GLOBALS["NUMBER_OF_DIGITS"],
        "IS_FILE_SAVED": GLOBALS["IS_FILE_SAVED"],
        "LEXER": GLOBALS["LEXER"],
        "TYPE": GLOBALS["BUFFERS"][idx].get("TYPE", "FILE")
    }
    GLOBALS["BUFFERS"][idx] = state

def load_buffer_state(idx):
    state = GLOBALS["BUFFERS"][idx]
    GLOBALS["FILENAME"] = state["FILENAME"]
    GLOBALS["BUFFER"] = state["BUFFER"]
    GLOBALS["LINE_INDEX"] = state["LINE_INDEX"]
    GLOBALS["COLUMN_INDEX"] = state["COLUMN_INDEX"]
    GLOBALS["NUMBER_OF_DIGITS"] = state["NUMBER_OF_DIGITS"]
    GLOBALS["IS_FILE_SAVED"] = state["IS_FILE_SAVED"]
    GLOBALS["LEXER"] = state["LEXER"]
    GLOBALS["CURRENT_BUFFER_INDEX"] = idx
    initBuffers()

def create_scratch_buffer():
    state = {
        "FILENAME": f"scratch_{len(GLOBALS['BUFFERS'])}",
        "BUFFER": [""],
        "LINE_INDEX": 0,
        "COLUMN_INDEX": [0],
        "NUMBER_OF_DIGITS": 1,
        "IS_FILE_SAVED": True,
        "LEXER": None,
        "TYPE": "SCRATCH"
    }
    GLOBALS["BUFFERS"].append(state)
    return len(GLOBALS["BUFFERS"]) - 1

def handle_buffer_switch():
    save_current_buffer_state()
    next_idx = (GLOBALS["CURRENT_BUFFER_INDEX"] + 1)
    if next_idx >= len(GLOBALS["BUFFERS"]):
        next_idx = create_scratch_buffer()
    load_buffer_state(next_idx)

def handle_go_to_main_buffer():
    save_current_buffer_state()
    load_buffer_state(0)

def handle_execute_buffer():
    import subprocess
    # On rejoint les lignes du buffer actuel
    command = "\n".join(GLOBALS["BUFFER"])
    if not command.strip(): return
    
    # On pourrait parser ici des commandes spécifiques à 'led'
    # Pour l'instant, on exécute comme une commande shell
    try:
        # On sort du mode plein écran temporairement pour voir la sortie ? 
        # Ou on capture et on affiche dans un nouveau buffer ?
        # L'énoncé suggère d'utiliser le texte pour "exécuter des commandes shell"
        # On va tenter une exécution simple et afficher le résultat dans un nouveau buffer
        result = subprocess.run(command, shell=True, capture_output=True, text=True)
        output = result.stdout + result.stderr
        
        save_current_buffer_state()
        new_idx = create_scratch_buffer()
        GLOBALS["BUFFERS"][new_idx]["BUFFER"] = output.split("\n")
        GLOBALS["BUFFERS"][new_idx]["COLUMN_INDEX"] = [len(l) for l in GLOBALS["BUFFERS"][new_idx]["BUFFER"]]
        GLOBALS["BUFFERS"][new_idx]["NUMBER_OF_DIGITS"] = get_max_digit_number(len(GLOBALS["BUFFERS"][new_idx]["BUFFER"]))
        load_buffer_state(new_idx)
    except Exception as e:
        pass


def get_max_digit_number(integer: int)->int:
    if integer < 10:  return 1
    elif integer < 100:   return 2
    elif integer < 1000:   return 3
    elif integer < 10000:   return 4
    elif integer < 100000:   return 5
    elif integer < 1000000:   return 6
    elif integer < 10000000:   return 7
    elif integer < 100000000:   return 8
    elif integer < 1000000000:   return 9
    else:   return None

def getch(nb_chars_to_read: int = 1):
    if sys.platform == "win32":
        buffer = b""
        for i in range(nb_chars_to_read):
            buffer += msvcrt.getch()
        return buffer
    else:
        fd = sys.stdin.fileno()
        old_settings = termios.tcgetattr(fd)
        try:
            tty.setraw(fd)  # mode raw = touche par touche
            ch = sys.stdin.read(nb_chars_to_read)
        finally:
            termios.tcsetattr(fd, termios.TCSADRAIN, old_settings)
        return ch.encode()


def handle_left_arrow():
    if GLOBALS["COLUMN_INDEX"][GLOBALS["LINE_INDEX"]] > 0:
        GLOBALS["COLUMN_INDEX"][GLOBALS["LINE_INDEX"]] -= 1
        GLOBALS["LINE_BUFFER_RIGHT"] = GLOBALS["LINE_BUFFER_LEFT"][-1] + GLOBALS["LINE_BUFFER_RIGHT"]
        GLOBALS["LINE_BUFFER_LEFT"] = GLOBALS["LINE_BUFFER_LEFT"][:-1]

def handle_right_arrow():
    if GLOBALS["COLUMN_INDEX"][GLOBALS["LINE_INDEX"]] < len(GLOBALS["LINE_BUFFER_LEFT"] + GLOBALS["LINE_BUFFER_RIGHT"]):
        GLOBALS["COLUMN_INDEX"][GLOBALS["LINE_INDEX"]] += 1
        GLOBALS["LINE_BUFFER_LEFT"] += GLOBALS["LINE_BUFFER_RIGHT"][0]
        GLOBALS["LINE_BUFFER_RIGHT"] = GLOBALS["LINE_BUFFER_RIGHT"][1:]

def handle_bottom_arrow():
    if GLOBALS["LINE_INDEX"] < len(GLOBALS["BUFFER"])-1:
        GLOBALS["BUFFER"][GLOBALS["LINE_INDEX"]] = GLOBALS["LINE_BUFFER_LEFT"] + GLOBALS["LINE_BUFFER_RIGHT"]
        GLOBALS["LINE_INDEX"] += 1
        if GLOBALS["COLUMN_INDEX"][GLOBALS["LINE_INDEX"]] > len(GLOBALS["BUFFER"][GLOBALS["LINE_INDEX"]]):
            GLOBALS["COLUMN_INDEX"][GLOBALS["LINE_INDEX"]] = len(GLOBALS["BUFFER"][GLOBALS["LINE_INDEX"]])
        initBuffers()

def handle_top_arrow():
    if GLOBALS["LINE_INDEX"] > 0:
        GLOBALS["BUFFER"][GLOBALS["LINE_INDEX"]] = GLOBALS["LINE_BUFFER_LEFT"] + GLOBALS["LINE_BUFFER_RIGHT"]
        GLOBALS["LINE_INDEX"] -= 1
        if GLOBALS["COLUMN_INDEX"][GLOBALS["LINE_INDEX"]] > len(GLOBALS["BUFFER"][GLOBALS["LINE_INDEX"]]):
            GLOBALS["COLUMN_INDEX"][GLOBALS["LINE_INDEX"]] = len(GLOBALS["BUFFER"][GLOBALS["LINE_INDEX"]])
        initBuffers()

def handle_ctrl_left_arrow():
    if GLOBALS["COLUMN_INDEX"][GLOBALS["LINE_INDEX"]] > 0:
        if not GLOBALS["LINE_BUFFER_LEFT"][-1].isalnum():
            while GLOBALS["COLUMN_INDEX"][GLOBALS["LINE_INDEX"]] > 0 and not GLOBALS["LINE_BUFFER_LEFT"][-1].isalnum():
                GLOBALS["COLUMN_INDEX"][GLOBALS["LINE_INDEX"]] -= 1
                GLOBALS["LINE_BUFFER_RIGHT"] = GLOBALS["LINE_BUFFER_LEFT"][-1] + GLOBALS["LINE_BUFFER_RIGHT"]
                GLOBALS["LINE_BUFFER_LEFT"] = GLOBALS["LINE_BUFFER_LEFT"][:-1]
        else:
            while GLOBALS["COLUMN_INDEX"][GLOBALS["LINE_INDEX"]] > 0 and GLOBALS["LINE_BUFFER_LEFT"][-1].isalnum():
                GLOBALS["COLUMN_INDEX"][GLOBALS["LINE_INDEX"]] -= 1
                GLOBALS["LINE_BUFFER_RIGHT"] = GLOBALS["LINE_BUFFER_LEFT"][-1] + GLOBALS["LINE_BUFFER_RIGHT"]
                GLOBALS["LINE_BUFFER_LEFT"] = GLOBALS["LINE_BUFFER_LEFT"][:-1]

def handle_ctrl_right_arrow():
    if GLOBALS["COLUMN_INDEX"][GLOBALS["LINE_INDEX"]] < len(GLOBALS["LINE_BUFFER_LEFT"] + GLOBALS["LINE_BUFFER_RIGHT"]):
        if not GLOBALS["LINE_BUFFER_RIGHT"][0].isalnum():
            while GLOBALS["COLUMN_INDEX"][GLOBALS["LINE_INDEX"]] < len(GLOBALS["LINE_BUFFER_LEFT"] + GLOBALS["LINE_BUFFER_RIGHT"]) and not GLOBALS["LINE_BUFFER_RIGHT"][0].isalnum():
                GLOBALS["COLUMN_INDEX"][GLOBALS["LINE_INDEX"]] += 1
                GLOBALS["LINE_BUFFER_LEFT"] += GLOBALS["LINE_BUFFER_RIGHT"][0]
                GLOBALS["LINE_BUFFER_RIGHT"] = GLOBALS["LINE_BUFFER_RIGHT"][1:]                      
        else:
            while GLOBALS["COLUMN_INDEX"][GLOBALS["LINE_INDEX"]] < len(GLOBALS["LINE_BUFFER_LEFT"] + GLOBALS["LINE_BUFFER_RIGHT"]) and GLOBALS["LINE_BUFFER_RIGHT"][0].isalnum():
                GLOBALS["COLUMN_INDEX"][GLOBALS["LINE_INDEX"]] += 1
                GLOBALS["LINE_BUFFER_LEFT"] += GLOBALS["LINE_BUFFER_RIGHT"][0]
                GLOBALS["LINE_BUFFER_RIGHT"] = GLOBALS["LINE_BUFFER_RIGHT"][1:]

def handle_begining_key():
    GLOBALS["LINE_BUFFER_RIGHT"] = GLOBALS["LINE_BUFFER_LEFT"] + GLOBALS["LINE_BUFFER_RIGHT"]
    GLOBALS["COLUMN_INDEX"][GLOBALS["LINE_INDEX"]] -= len(GLOBALS["LINE_BUFFER_LEFT"])
    GLOBALS["LINE_BUFFER_LEFT"] = ""

def handle_end_key():
    GLOBALS["COLUMN_INDEX"][GLOBALS["LINE_INDEX"]] += len(GLOBALS["LINE_BUFFER_RIGHT"])
    GLOBALS["LINE_BUFFER_LEFT"] += GLOBALS["LINE_BUFFER_RIGHT"]
    GLOBALS["LINE_BUFFER_RIGHT"] = ""

def handle_base_events(char: chr)->bool:
        
        if char == GLOBALS["ESCAPE_KEY"]:
            if sys.platform == "win":   return False
            else:
                char = getch()
                if char == GLOBALS["ESCAPE_KEY"]: return False
                elif char == b"[":
                    char_decoded = getch().decode()
                    if char_decoded == GLOBALS["LINUX_RIGHT_ARROW_KEY"]:
                        handle_right_arrow()

                    elif char_decoded == GLOBALS["LINUX_LEFT_ARROW_KEY"]:
                        handle_left_arrow()

                    elif char_decoded == GLOBALS["LINUX_BOTTOM_ARROW_KEY"]: #bottom arrow
                        handle_bottom_arrow()

                    elif char_decoded == GLOBALS["LINUX_TOP_ARROW_KEY"]:
                        handle_top_arrow()

                    elif char_decoded == GLOBALS["LINUX_BEGINING_KEY"]:
                        handle_begining_key()

                    elif char_decoded == GLOBALS["LINUX_END_KEY"]:
                        handle_end_key()

                    elif char_decoded == "1":
                        char_decoded = getch(3).decode()
                        if char_decoded == GLOBALS["LINUX_CTRL_RIGHT_ARROW_KEY"]:
                            handle_ctrl_right_arrow()

                        elif char_decoded == GLOBALS["LINUX_CTRL_LEFT_ARROW_KEY"]:
                            handle_ctrl_left_arrow()

        #arrows require a special treatment
        elif char == GLOBALS["WIN_CURSOR_KEY"]:
            char_decoded = getch().decode()

            if char_decoded == GLOBALS["WIN_RIGHT_ARROW_KEY"]:
                handle_right_arrow()

            elif char_decoded == GLOBALS["WIN_LEFT_ARROW_KEY"]:
                handle_left_arrow()

            elif char_decoded == GLOBALS["WIN_BOTTOM_ARROW_KEY"]: #bottom arrow
                handle_bottom_arrow()

            elif char_decoded == GLOBALS["WIN_TOP_ARROW_KEY"]:
                handle_top_arrow()

            elif char_decoded == GLOBALS["WIN_BEGINING_KEY"]:
                handle_begining_key()

            elif char_decoded == GLOBALS["WIN_END_KEY"]:
                handle_end_key()

            elif char_decoded == GLOBALS["WIN_CTRL_RIGHT_ARROW_KEY"]:
                handle_ctrl_right_arrow()

            elif char_decoded == GLOBALS["WIN_CTRL_LEFT_ARROW_KEY"]:
                handle_ctrl_left_arrow()
                            
        elif char == GLOBALS["WIN_DELETE_KEY"] or char == GLOBALS["LINUX_DELETE_KEY"]: #delete
            if GLOBALS["COLUMN_INDEX"][GLOBALS["LINE_INDEX"]] == 0:
                if GLOBALS["LINE_INDEX"] != 0:
                    GLOBALS["COLUMN_INDEX"][GLOBALS["LINE_INDEX"]-1] = len(GLOBALS["BUFFER"][GLOBALS["LINE_INDEX"]-1])
                    GLOBALS["BUFFER"][GLOBALS["LINE_INDEX"]-1] += GLOBALS["LINE_BUFFER_RIGHT"]
                    GLOBALS["BUFFER"].pop(GLOBALS["LINE_INDEX"])
                    GLOBALS["COLUMN_INDEX"].pop(GLOBALS["LINE_INDEX"])
                    GLOBALS["LINE_INDEX"] -= 1
                    initBuffers()
                    GLOBALS["NUMBER_OF_DIGITS"] = get_max_digit_number(len(GLOBALS["BUFFER"]))   
                    GLOBALS["IS_FILE_SAVED"] = False
            else:
                GLOBALS["LINE_BUFFER_LEFT"] = GLOBALS["LINE_BUFFER_LEFT"][:-1]
                GLOBALS["COLUMN_INDEX"][GLOBALS["LINE_INDEX"]] -= 1
                GLOBALS["IS_FILE_SAVED"] = False

        elif char == GLOBALS["NEWLINE_KEY"]: #newline
            GLOBALS["COLUMN_INDEX"].insert(GLOBALS["LINE_INDEX"]+1,0)
            GLOBALS["BUFFER"][GLOBALS["LINE_INDEX"]] = GLOBALS["LINE_BUFFER_LEFT"]
            GLOBALS["BUFFER"].insert(GLOBALS["LINE_INDEX"]+1,GLOBALS["LINE_BUFFER_RIGHT"])
            GLOBALS["LINE_INDEX"] += 1
            initBuffers()
            GLOBALS["NUMBER_OF_DIGITS"] = get_max_digit_number(len(GLOBALS["BUFFER"]))
            GLOBALS["IS_FILE_SAVED"] = False

        elif char == GLOBALS["SAVE_KEY"]:
            GLOBALS["BUFFER"][GLOBALS["LINE_INDEX"]] = GLOBALS["LINE_BUFFER_LEFT"] + GLOBALS["LINE_BUFFER_RIGHT"]
            with open(GLOBALS["FILENAME"],"w") as f:
                f.write("\n".join(GLOBALS["BUFFER"]))
            GLOBALS["IS_FILE_SAVED"] = True

        elif char == GLOBALS["TAB_KEY"]:
            GLOBALS["LINE_BUFFER_LEFT"] += "    "
            GLOBALS["COLUMN_INDEX"][GLOBALS["LINE_INDEX"]] += 4
            GLOBALS["IS_FILE_SAVED"] = False

        elif char == GLOBALS["CTRL_B_KEY"]:
            handle_buffer_switch()

        elif char == GLOBALS["CTRL_G_KEY"]:
            handle_go_to_main_buffer()

        elif char == GLOBALS["CTRL_E_KEY"]:
            handle_execute_buffer()
        
        else:
            char_decoded = char.decode("utf-8","replace")
            if char_decoded.isprintable():
                GLOBALS["LINE_BUFFER_LEFT"] += char_decoded
                GLOBALS["COLUMN_INDEX"][GLOBALS["LINE_INDEX"]] += 1
                GLOBALS["IS_FILE_SAVED"] = False
        return True