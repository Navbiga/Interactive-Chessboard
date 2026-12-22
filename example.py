import chessboard as b

gui = b.Chessboard('white') # 'black' if you want to be black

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