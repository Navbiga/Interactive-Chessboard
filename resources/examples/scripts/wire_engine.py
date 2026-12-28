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
import chess
import random

# We make a object
gui = Chessboard()

def pick_move(board):
    """Pick a random legal move, or None if no legal moves exist."""

    # list all legal moves (python-chess)

    legal_moves = list(board.legal_moves)
    if not legal_moves:
        return None
    
    return random.choice(legal_moves)


# The game loop keeps the chessboard updating
while True:

    event = gui.update()
    if event == 'quit':
        break

    # Let the next frame draw the player's move and play its sound first
    if event == 'move':
        continue
    
    # If the turn is white wait for players move
    if gui.board.turn == chess.WHITE:
        continue

    # If the turn is black we pick a move as the engine
    elif gui.board.turn == chess.BLACK:

        # If you want to wire your engine you just make the move here the move your engine plays
        move =  pick_move(gui.board)
        if move:
            gui.board.push(move)

   


