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

fen = '5r1k/6pp/8/3Q2N1/8/8/8/6K1 w - - 0 1'

# Python-chess chessboard command to load fen
gui.board.set_fen(fen)

# The game loop keeps the chessboard updating
while True:
    if gui.update() == 'quit':
        break