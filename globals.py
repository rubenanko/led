from typing import List
import sys, os
import json

CONFIG_PATH = os.path.abspath(os.path.join(__file__,"../config.json"))

GLOBALS = {}

#globals
GLOBALS["CURRENT_BUFFER_INDEX"] = 0
GLOBALS["BUFFERS"] = []
GLOBALS["PAPERCLIP"] = None

# Les clés suivantes seront synchronisées avec GLOBALS["BUFFERS"][GLOBALS["CURRENT_BUFFER_INDEX"]]
GLOBALS["FILENAME"] = None
GLOBALS["BUFFER"]: List[str] = None #lines of the opened file
GLOBALS["MODULE_BUFFER"]: List[str] = None # a display for modules
GLOBALS["LINE_BUFFER_LEFT"]: str = None
GLOBALS["LINE_BUFFER_RIGHT"]: str = None
GLOBALS["LINE_INDEX"]: int = 0
GLOBALS["COLUMN_INDEX"]: List[int] = None
GLOBALS["NUMBER_OF_DIGITS"]: int = None
GLOBALS["IS_FILE_SAVED"]:bool = None
GLOBALS["LEXER"] = None

#KEY CODES
GLOBALS["ESCAPE_KEY"] = b"\x1b"
GLOBALS["SAVE_KEY"] = b"\x13"
GLOBALS["WIN_DELETE_KEY"] = b"\x08"
GLOBALS["WIN_CURSOR_KEY"] = b"\xe0"
GLOBALS["WIN_LEFT_ARROW_KEY"] = "K"
GLOBALS["WIN_RIGHT_ARROW_KEY"] = "M"
GLOBALS["WIN_BOTTOM_ARROW_KEY"] = "P"
GLOBALS["WIN_TOP_ARROW_KEY"] = "H"
GLOBALS["WIN_END_KEY"] = "O"
GLOBALS["WIN_BEGINING_KEY"] = "G"
GLOBALS["WIN_CTRL_LEFT_ARROW_KEY"] = "s"
GLOBALS["WIN_CTRL_RIGHT_ARROW_KEY"] = "t"
GLOBALS["LINUX_LEFT_ARROW_KEY"] = "D"
GLOBALS["LINUX_RIGHT_ARROW_KEY"] = "C"
GLOBALS["LINUX_BOTTOM_ARROW_KEY"] = "B"
GLOBALS["LINUX_TOP_ARROW_KEY"] = "A"
GLOBALS["LINUX_END_KEY"] = "F"
GLOBALS["LINUX_BEGINING_KEY"] = "H"
GLOBALS["LINUX_CTRL_LEFT_ARROW_KEY"] = ";5D"
GLOBALS["LINUX_CTRL_RIGHT_ARROW_KEY"] = ";5C"
GLOBALS["LINUX_DELETE_KEY"] = b"\x7f"
GLOBALS["NEWLINE_KEY"] = b"\r"
GLOBALS["TAB_KEY"] = b"\t"
GLOBALS["CTRL_K_KEY"] = b"\x0b"
GLOBALS["CTRL_P_KEY"] = b"\x10"
GLOBALS["CTRL_L_KEY"] = b"\x0c"
GLOBALS["CTRL_O_KEY"] = b"\x0f"
GLOBALS["CTRL_W_KEY"] = b"\x17"
GLOBALS["CTRL_Q_KEY"] = b"\x11"
GLOBALS["CTRL_D_KEY"] = b"\x04"
GLOBALS["CTRL_C_KEY"] = b"\x03"
GLOBALS["CTRL_X_KEY"] = b"\x18"
GLOBALS["CTRL_V_KEY"] = b"\x16"
GLOBALS["CTRL_B_KEY"] = b"\x02" # Switch/Create Buffer
GLOBALS["CTRL_G_KEY"] = b"\x07" # Go to Main Buffer
GLOBALS["CTRL_E_KEY"] = b"\x05" # Execute Buffer Content

# reading the configuration
with open(CONFIG_PATH,"r") as config:
        CONFIG = json.loads(config.read())