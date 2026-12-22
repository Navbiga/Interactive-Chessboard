# Interactive chessboard
### Summary:
Need a chess GUI for your Python project without spending a whole weekend fighting Pygame drag and drop logic, promotions, and SFX? This lightweight library drops a clean, interactive chessboard right into your window. It is built on top of **pygame** and **python-chess**. Just call `board.push()` and let the library handle the visuals, legal move highlights, and SFX.

> [!NOTE]
> This library is still pretty new and there may be some bugs, but you are more than welcome to try it out. I am actively updating it and planning to publish it to PyPI in the near future.

![Graphic look](resources/examples/preview/example.png)

*if you want more images of how the board looks go to* `resources/examples/preview`

## Table of Contents
- [Features](#features)
- [Installation](#installation)
- [Library commands](#library-commands)
- [Config.py](#configpy)
- [Make your own resources](#making-your-own-resources)

## Features

You can customize your graphical look with:

- **27 chessboard styles**
- **58 piece sets**

The chessboard is interactive, **it handles clicks with `python-chess`** to validate if your move is legal and then moves your piece to the square. 

The library is stripped of useless stuff like the eval bar so everyone can customize it themselves and use it with any
chess related project

The library has **many commands** for the control of the board so **you can make your own projects** like:

- **Training NNUE** to play chess
- Analyzing positions with Lichess database (open source)
- or even doing a **co-op** if you want to dig inside the lib

*For more info about the commands go to the chapter below installation*

## Installation

On the github page you can find the **green Code button** when you click it you can find **Download zip**. If you use git feel free to clone it into your folder.

![Github Zip Download](resources/examples/md/github_zip_download.png)

After you download the zip **unwrap it**, I believe you know how to do that *(if not ask ai)* and move it to your folder / directory where you want to work with it.

You will have to install `pygame-ce` and `python-chess`
```
pip install pygame-ce
pip install python-chess
```
After that create a new python file and import the `chessboard.py`. and you will be using the library

![Import](resources/examples/md/import_new.png)

## Library commands

lets start off with the basics and slowly make it more complex.

```python
board = Chessboard('white') # 'black' if you want to be black

while run:
    event = board.update()
    if event == 'quit':
        break
```
This is the bare minimum the first line makes an object and starts the chessboard. Next there is a `while` loop and the `board.update()`. You need this to update the window if you don't include it you will get a frozen window, but at the same time it outputs something if something happens. If it outputs `'quit'` it means the window closed so you know when to break our `while` loop. also if the python file finishes the window automatically closes. lets move on

```python
gui = Chessboard('white') # 'black' if you want to be black

run = True

while run:

    event = gui.update()

    # If window closes
    if event == 'quit':
        run = False

    # If the user moves
    if event == 'move':

        # We get the last move with the python-chess function .pop() (check out their documentation)
        last_move = gui.board.pop()

        # We push back the move so we don't affect the board
        gui.board.push(last_move)

        # We print the last move
        print(last_move)
```

This program prints the info for every move **that the USER did**. If you push the board manually with `board.push()` the function won't output this. This can be used in various ways for example lets say we have an engine vs a player we don't want to let the player move the engine's pieces when it's the engine's turn so when the player moves we can freeze the board like this. You will be able to use commands like `board.push()` but the user won't be able to do anything with the chessboard itself.
```python
gui.is_frozen = True    # freezes the board
```
Also when I say `board.push()` I am using simple `python-chess` chessboard commands please make sure to check out their documentation here https://python-chess.readthedocs.io/en/latest/ . It works exactly the same and will make you able to do almost anything with the board

Now lets look at other commands and functions. There are not so many because of the amount of things `python-chess` lets you do so that is something that made this 100 times easier

```python
gui.set_theme('brown', 'cburnett')
```

This function lets you choose the theme of your board and your chess pieces. **The first parameter is the name of the chessboard** in `resources/boards/` and **the second is the name of the folder of the piece set** that you want which you can find in `resources/pieces/`. If you don't specify this in the program it will choose the preset chessboard and piece set that is specified in `config.py` in the class `Theme`. For more info check the [Config.py](#configpy) chapter.

```python
# loads the sounds for the moves from this folder
gui.load_sounds('lichess.org')

# If turned to False no sounds will be played
gui.sounds = False
```

This function loads the sound of the folder specified in the first parameter the folders are located here `resources/sounds/`. Currently there is only `lichess.org` to choose from. If you want to make your own sounds as well as chessboards and piece sets on your own check out the [Making your own resources](#making-your-own-resources) chapter. As for `gui.sounds = False` that is pretty self explanatory. Also in `config.py` in the class `Sounds` you can preset it to `ENABLED = False` and set the preset folder that `gui.load_sounds()` loads. For more info check the [Config.py](#configpy) chapter.

```python
# rotates the entire board
gui.rotate_board()

# rotates the entire board if the user moves (if set to True)
gui.turn_board = True
```

This function is very handy it rotates the whole board around making the player on the top now at the bottom. As for `turn_board = True` if you enable this the board will move with every **USER move** if I am not mistaken if you do `board.push()` the board won't turn you can fix this with the `rotate_board()` function if needed.

```python

# Highlights the square on the board with the RGB and alpha specified
gui.highlight('a4', (255, 255, 255), 20) #pos, RGB, alpha

# Unhighlights the square on the board
gui.unhighlight('a4') # pos

# Highlights all squares with the RGB and alpha specified
gui.highlight_all((255, 255, 255), 20) # RGB, alpha
```

Yeah these are pretty self explanatory I think you get it.

Now these are all important variables and functions that this lib has. As I already said almost all of the flexibility comes from `python-chess` chessboard. 

## `config.py`
Now lets take a little peek into `config.py` you don't have to read this the presets there are pretty self explanatory.

first lets look into the class `Display` that configures the display you guessed it!

```python
class Display:
    SCREEN_WIDTH = 800
    SCREEN_HEIGHT = 800
    FULLSCREEN = False
    BOARD_SIZE = 600 
    SQUARE_SIZE = BOARD_SIZE / 8
    FPS = 144 # The amount of times the screen refreshes
```

This is all probably clear but to make sure the screen width and height will configure how big (in pixels) the window will be. If you turn on `FULLSCREEN` the screen width and height will automatically sync with your screen. The `BOARD_SIZE` configures how big (again in pixels) the board will be. The `FPS` is how many times the board will refresh in a second.

Next lets look into `Theme` and `Sounds`

```python
class Theme:
    BOARD_STYLE = "blue"
    PIECE_SET = "cburnett"

class Sounds:
    ENABLED = True
    THEME = 'lichess.org'
```

This is what I was talking about while explaining `set_theme()` and `load_sounds()`. The style that you enter will be automatically chosen so no need to call `set_theme()` or `load_sounds()` in case of choosing sfx. For more info check the `set_theme()` or `load_sounds()` function description.

And lastly lets look into class `Highlight`

```python
class Highlight:
    # The color of the selected square
    SELECTED_COLOR = (20, 85, 30)
    SELECTED_ALPHA = 128

    # The color of the last move highlighting
    LAST_MOVE_COLOR = (155, 199, 0)
    LAST_MOVE_ALPHA = 105
```

This is also pretty self explanatory. First the `SELECTED_COLOR` and `SELECTED_ALPHA` this is how the piece that the user chooses to move with will be highlighted and second `LAST_MOVE_COLOR` and `LAST_MOVE_ALPHA` when a player makes a move that move gets highlighted this way for the other player to see what they played the next move this will be cleared and another move will be highlighted.

This marks the see-through of the whole `config.py`.

## Making your own resources

In this chapter we will talk about how to import your own chessboards, pieces and sounds.

### Boards

First lets look at how to make your own chessboards.

The chessboard is basically an image sliced into 64 individual squares. The chessboard **can be any pixel size** the program automatically scales it into a perfect square with the pixel size that is needed. But for the sake of scaling issues at least make the **height and width the same**. You can make your chessboard in two format types which are **JPG and PNG**

![Chessboard_folder](resources/examples/md/boards.png)

Now you will want to import your chessboard here `resources/boards/` you can name it how you want. Now to select the chessboard you can either set the preset in `config.py` or call the function `set_theme()`. For more info check out the function in the [Library commands](#library-commands) chapter.

### Pieces

Now lets look at how to make your own piece sets

So first you will want to create all of your chess pieces you need a **PNG** image for every chess piece and for every chess color. That makes it **12 images**. Same as for the chessboard you can have **any pixel size just for the sake of scaling issues make the height and the width the same**.

Now that you have an image for every piece you will want to create a folder with the name of your piece set here `resources/pieces/`.

![Pieces_folders](resources/examples/md/pieces_folders.png)

**Import your 12 images into this folder and you will need them to be named like this.**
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

If you correctly imported your `png` files you should be able to use `set_theme()` to set the pieces that you are using. For more info check out the function in the [Library commands](#library-commands) chapter.

*My own piece set is in the `rusted` folder if you want to check it out. It's not very good but I did it*

### Sounds

Now lets look at sounds.

So for sounds you will need 7 `ogg` files with each one playing when the action happens (`move`, `capture`, `check`, `checkmate`, `promotion`, `castle`, `draw`). The process is pretty much the same as the pieces process. You will want to create a folder here `resources/sounds/` and the folder name is the name of your sounds.

![folder_creation](resources/examples/md/create_sound_folder.png)

You will want to import your `ogg` files and name them like this. If an action's file is missing, the library will fall back to `Move.ogg` (if you want to have an action silent then just import an `.ogg` file that doesn't play anything).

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

If you did everything correctly you should be able to load your sound with `load_sounds()` or preset it in `config.py`. Also make sure that you have `ENABLED = True` in the class `Sounds` in `config.py`. For more info check out either the `load_sounds()` in [Library commands](#library-commands) chapter or the class `Sounds` in [Config.py](#configpy) chapter


This marks the end of everything you can make your own resources for without digging in code.