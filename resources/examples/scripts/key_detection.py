import sys 
from pathlib import Path

# Only needed so this example can find chessboard.py from a subfolder.
# If your script is in the same folder as chessboard.py, you can remove this.
for parent in Path(__file__).resolve().parents:
    if (parent / "chessboard.py").is_file():
        sys.path.insert(0, str(parent))
        break

#------------------------------------

# import
import pygame
from chessboard import Chessboard

# Create an object
gui = Chessboard()

while True:
    # If window closes
    if gui.update() == 'quit':
        break

    # If event is left arrow key down
    for event in gui.events:
        if event.type == pygame.KEYDOWN and event.key == pygame.K_LEFT:

            # If there is a move to undo undo it
            if gui.board.move_stack:
                gui.board.pop()