import sys 
from pathlib import Path

# Only needed so this example can find chessboard.py from a subfolder.
# If your script is in the same folder as chessboard.py, you can remove this.
for parent in Path(__file__).resolve().parents:
    if (parent / "chessboard.py").is_file():
        sys.path.insert(0, str(parent))
        break

#------------------------------------

# Import Chessboard
from chessboard import Chessboard

# We make a object
gui = Chessboard()

# We set the theme to something
gui.set_theme('green', 'fantasy')

# The game loop keeps the chessboard updating
while True:
    if gui.update() == 'quit':
        break