
# Config.py 

class Display:
    SCREEN_WIDTH = 600
    SCREEN_HEIGHT = 600
    FULLSCREEN = False   # if you eneble this then the window will be in full screen the scrren widht and height doesnt matter
    BOARD_SIZE = 600
    SQUARE_SIZE = BOARD_SIZE / 8
    FPS = 144

class Theme:
    # Note this is the preset you can change it directly with Chessboard.set_theme("marble", "anime") in your file
    BOARD_STYLE = "blue"
    PIECE_SET = "cburnett"

class Sounds:
    ENABLED = True
    THEME = 'lichess.org'
    
class Highlight:
    # The color of the selected square
    SELECTED_COLOR = (20, 85, 30)
    SELECTED_ALPHA = 128

    # The color of the last move highlighting
    LAST_MOVE_COLOR = (155, 199, 0)
    LAST_MOVE_ALPHA = 105
