# Interactive Chessboard
### Summary:
Need a chess GUI for your Python project without spending a whole weekend fighting Pygame drag-and-drop logic, promotions, and SFX? This lightweight library drops a clean, interactive chessboard right into your window. It is built on top of **pygame** and **python-chess**. Just call `board.push()` and let the library handle the visuals, legal move highlights, and SFX.

> [!NOTE]
> This library is still pretty new and there may be some bugs, but you are more than welcome to try it out. I am actively updating it and planning to publish it to PyPI in the near future.

![Traxler Counterattack](resources/examples/preview/traxler_counterattack.gif)

*If you want more images of how the board looks, go to* `resources/examples/preview`

## Table of Contents
- [Features](#features)
- [Installation](#installation)
- [Library commands](#library-commands)
- [Config.py](#configpy)
- [Simple Python-chess commands](#simple-python-chess-commands)
- [Make your own resources](#making-your-own-resources)

## Features

You can customize your graphical look with:

- **24 chessboard styles**
- **58 piece sets**

The chessboard is interactive: **it handles clicks with `python-chess`** to validate if your move is legal and then moves your piece to the square.

The library is stripped of unnecessary extras like the eval bar so everyone can customize it themselves and use it with any chess-related project.

The library has **many commands** for controlling the board, so **you can make your own projects** like:

- **Training NNUE** to play chess
- Analyzing positions with the Lichess database (open source)
- Or even building a **co-op** mode if you want to dig inside the library

*For more info about the commands, go to the chapter below Installation.*

## Installation

On the GitHub page, click the **green Code button** and select **Download ZIP**. If you use Git, feel free to clone it into your folder.

![Github Zip Download](resources/examples/md/github_zip_download.png)

After you download the ZIP, **extract it** (I believe you know how to do that — *if not, ask AI*) and move it into the folder/directory where you want to work with it.

You will have to install `pygame-ce` and `python-chess`:
```bash
pip install pygame-ce
pip install python-chess
```
After that, create a new Python file, import `chessboard.py`, and you are ready to go.

![Import](resources/examples/md/import_new.png)

## Library commands

Before we start, I want to say that you can **check out *resources/examples/scripts*, where you can find these and more code examples**. I think learning from examples is very effective. You can directly run them and they will work — just ignore the extra code at the top, it is only there to locate and load `chessboard.py` from a subfolder.

Let's start off with the basics and slowly make it more complex.

```python
gui = Chessboard('white')  # 'black' if you want to play as black

while True:
    status = gui.update()
    if status == 'quit':
        break
```
This is the bare minimum. The first line creates an object and starts the chessboard. Next, there is a `while` loop and `gui.update()`. You need this to update the window — if you don't include it, you will get a frozen window. At the same time, it returns a string when something happens. If it returns `'quit'`, it means the window was closed, so you know when to break the `while` loop. Also, if the Python file finishes, the window automatically closes. Let's move on!

```python
gui = Chessboard('white')  # 'black' if you want to play as black

while True:
    status = gui.update()

    # If the window closes
    if status == 'quit':
        break

    # If the user makes a move
    if status == 'move':
        # Get the last move with the python-chess method .pop()
        last_move = gui.board.pop()

        # Push the move back so we don't change the board
        gui.board.push(last_move)

        # Print the last move
        print(last_move)
```

This program prints the info for every move **that the USER makes**. If you update the board manually with `board.push()`, `gui.update()` won't return `'move'`. This is useful in several ways — for example, in an engine vs. player game where you don't want the player to move the engine's pieces during the engine's turn. When the player moves, you can freeze the board like this (you will still be able to use commands like `board.push()`, while the user won't be able to interact with the board):
```python
gui.is_frozen = True  # freezes the board
```
When I mention `board.push()`, I am using the standard `python-chess` `Board`. You can check out some of the basic commands in the [Simple Python-chess commands](#simple-python-chess-commands) chapter. For the full list, check out their documentation here: https://python-chess.readthedocs.io/en/latest/. It works the exact same way and lets you do almost anything with the board.

Now let's look at the other commands and functions. There aren't many because of how much `python-chess` already gives us, which made building this 100 times easier.

```python
gui.set_theme('brown', 'cburnett')
```

This function lets you choose the theme of your board and your chess pieces. **The first parameter is the name of the chessboard** in `resources/boards/`, and **the second is the name of the piece set folder** in `resources/pieces/`. If you don't specify this in the program, it will use the defaults set in `config.py` inside the `Theme` class. For more info, check the [Config.py](#configpy) chapter.

```python
# Load the move sounds from this folder
gui.load_sounds('lichess.org')

# If set to False, no sounds will be played
gui.play_sounds = False
```

This function loads sounds from the folder specified in the first parameter, located in `resources/sounds/`. Currently, only `lichess.org` is included. If you want to create your own sounds, chessboards, and piece sets, check out the [Making your own resources](#making-your-own-resources) chapter. `gui.play_sounds = False` is pretty self-explanatory. In `config.py`, inside the `Sounds` class, you can also preset `ENABLED = False` and choose the default folder that `gui.load_sounds()` loads. For more info, check the [Config.py](#configpy) chapter.

```python
# Rotate the entire board
gui.rotate_board()

# Rotate the entire board after every user move (if set to True)
gui.turn_board = True
```

This function is very handy — it rotates the whole board so the player who was on top is now at the bottom. If you enable `turn_board = True`, the board will rotate after every **USER move**. Calling `board.push()` won't rotate the board automatically, so call `gui.rotate_board()` yourself if needed.

```python
# Highlight a square on the board with the specified RGB color and alpha
gui.highlight('a4', (255, 255, 255), 20)  # pos, RGB, alpha

# Unhighlight a square on the board
gui.unhighlight('a4')  # pos

# Highlight all squares with the specified RGB color and alpha
gui.highlight_all((255, 255, 255), 20)  # RGB, alpha
```
These are pretty self-explanatory — I think you get the idea.

Now let's look at one last thing. I can imagine people wanting to use Pygame events for all kinds of features — for example, pressing the left arrow key to call `board.pop()` and undo the last move. For this reason, I added a `gui.events` variable that stores the current frame's Pygame events. Here is an example of how to use it:

```python
import pygame
from chessboard import Chessboard

gui = Chessboard()

while True:
    # If the window closes
    if gui.update() == 'quit':
        break

    # If the left arrow key is pressed
    for event in gui.events:
        if event.type == pygame.KEYDOWN and event.key == pygame.K_LEFT:
            # Only undo if there is a move to undo
            if gui.board.move_stack:
                gui.board.pop()
```

Those are all the important variables and functions this library has. As I mentioned, most of the flexibility comes directly from `python-chess`.

## `config.py`
Now let's take a quick peek into `config.py`. You don't have to read this — the presets are pretty self-explanatory.

First, let's look at the `Display` class, which configures the display (you guessed it!):

```python
class Display:
    SCREEN_WIDTH = 800
    SCREEN_HEIGHT = 800
    FULLSCREEN = False
    BOARD_SIZE = 600
    SQUARE_SIZE = BOARD_SIZE / 8
    FPS = 144  # How many times the screen refreshes per second
```

This is all probably clear, but just to be sure: `SCREEN_WIDTH` and `SCREEN_HEIGHT` set how big the window is in pixels. If you turn on `FULLSCREEN`, the width and height automatically match your screen. `BOARD_SIZE` configures how big the board is (again, in pixels). `FPS` is how many times the board refreshes per second.

Next, let's look at `Theme` and `Sounds`:

```python
class Theme:
    BOARD_STYLE = "blue"
    PIECE_SET = "cburnett"

class Sounds:
    ENABLED = True
    THEME = 'lichess.org'
```

These are the defaults I mentioned when explaining `set_theme()` and `load_sounds()`. Whatever you set here is loaded automatically, so you don't need to call `set_theme()` or `load_sounds()` unless you want to change them at runtime. For more info, check the descriptions of `set_theme()` and `load_sounds()`.

Lastly, let's look at the `Highlight` class:

```python
class Highlight:
    # The color of the selected square
    SELECTED_COLOR = (20, 85, 30)
    SELECTED_ALPHA = 128

    # The color of the last move highlight
    LAST_MOVE_COLOR = (155, 199, 0)
    LAST_MOVE_ALPHA = 105
```

This is also pretty self-explanatory. `SELECTED_COLOR` and `SELECTED_ALPHA` control how the selected piece's square is highlighted. `LAST_MOVE_COLOR` and `LAST_MOVE_ALPHA` highlight the last move played so the other player can clearly see it; on the next move, it clears and moves to the new last move.

That covers the entirety of `config.py`.

## Simple Python-chess commands

I made a little cheat sheet for anyone to look at. This covers the most essential `python-chess` commands to control the chessboard. It may be enough for most people, but if you want the full list or more details about a function, check out the full [python-chess documentation](https://python-chess.readthedocs.io/en/latest).

```python
import chess

# Making, converting & undoing moves
gui.board.push(chess.Move.from_uci("e2e4"))  # Push a Move object (not checked for legality)
gui.board.push_uci("e7e5")                   # Push from UCI notation
gui.board.push_san("Nf3")                    # Push from SAN notation
move = gui.board.parse_san("Nc6")            # Parse SAN into a Move without playing it
san_str = gui.board.san(move)                # Convert a Move back to SAN in this position
gui.board.pop()                              # Undo and return the last move
last_move = gui.board.peek()                 # Read the last move without undoing

# Loading, reading & resetting positions
gui.board.set_fen("5r1k/6pp/8/3Q2N1/8/8/8/6K1 w - - 0 1")  # Load a FEN string
current_fen = gui.board.fen()                # Get the current FEN string
gui.board.reset()                            # Fully restore the starting position
gui.board.clear_stack()                      # Clear only the move stack

# Checking turns & legal moves
gui.board.turn                               # chess.WHITE or chess.BLACK
gui.board.legal_moves                        # LegalMoveGenerator (use list(...) or "in")
gui.board.is_legal(chess.Move.from_uci("g1f3"))  # Check if a move is legal

# Game state & end conditions
gui.board.is_check()
gui.board.is_checkmate()
gui.board.is_stalemate()
gui.board.is_insufficient_material()         # Check if there is insufficient material to checkmate
gui.board.is_game_over()                     # Check if the game is over
gui.board.outcome()                          # Returns a chess.Outcome object (or None); use .result() for "1-0"
```

> **Good to know:**
> - `push_uci()`, `push_san()`, and `parse_san()` raise `ValueError` for invalid or illegal input (and `set_fen()` raises `ValueError` for a syntactically invalid FEN).
> - `pop()` and `peek()` raise `IndexError` if the move stack is empty.
> - `push()` does not validate legality — make sure the move is legal (or a null move) first.

Hope this was understandable and helpful! I tried to keep it brief so you don't have to read a wall of text — otherwise it's just better to look at the documentation (tbh maybe it's better to look at the documentation anyway).

## Making your own resources

In this chapter, we'll talk about how to add your own chessboards, pieces, and sounds.

### Boards

First, let's look at how to add your own chessboards.

The chessboard is basically an image divided into 64 squares. It **can be any pixel size** — the program automatically scales it to fit. However, to avoid scaling distortion, make sure the **height and width are equal**. Two image formats are supported: **JPG and PNG**.

![Chessboard_folder](resources/examples/md/boards.png)

Place your chessboard image in `resources/boards/` — you can name it whatever you want. To select it, either set the default in `config.py` or call `set_theme()`. For more info, check the function in the [Library commands](#library-commands) chapter.

### Pieces

Now let's look at how to add your own piece sets.

You will need a **PNG** image for every chess piece and color — that's **12 images** in total. Just like the chessboard, they can be **any pixel size, as long as the height and width are equal**.

Create a folder named after your piece set inside `resources/pieces/`.

![Pieces_folders](resources/examples/md/pieces_folders.png)

**Place your 12 images into this folder and name them like this:**
```
white_king    wk.png
white_knight  wn.png
white_queen   wq.png
white_rook    wr.png
white_bishop  wb.png
white_pawn    wp.png

black_king    bk.png
black_knight  bn.png
black_queen   bq.png
black_rook    br.png
black_bishop  bb.png
black_pawn    bp.png
```
![Pieces_naming](resources/examples/md/pieces_naming.png)

Once your PNG files are in place, you can select them with `set_theme()`. For more info, check the [Library commands](#library-commands) chapter.

*My own piece set is in the `rusted` folder if you want to check it out. It's not very good, but I made it!*

### Sounds

Now let's look at sounds.

For sounds, you will need 7 `.ogg` files — one for each action (`move`, `capture`, `check`, `checkmate`, `promotion`, `castle`, `draw`). Create a folder named after your sound pack inside `resources/sounds/`.

![folder_creation](resources/examples/md/create_sound_folder.png)

Place your `.ogg` files inside and name them like this. If an action's file is missing, the library falls back to `Move.ogg` (if you want an action to be silent, just add a silent `.ogg` file).

```
Normal_move     Move.ogg
Capture         Capture.ogg
Check           Check.ogg
Checkmate       Checkmate.ogg
Promotion       Promote.ogg
Castle          Castle.ogg
Draw            Draw.ogg
```
![sound_naming](resources/examples/md/sound_naming.png)

Once everything is in place, load your sound pack with `load_sounds()` or set it as the default in `config.py`. Also make sure `ENABLED = True` is set in the `Sounds` class in `config.py`. For more info, check `load_sounds()` in the [Library commands](#library-commands) chapter or the `Sounds` class in the [Config.py](#configpy) chapter.

This covers everything you can customize without digging into the code.