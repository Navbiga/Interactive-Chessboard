import chess
import pygame
from config import Display, Theme, Highlight, Sounds
import os

# This is used to translate what is on the python-chess chessboard to something my program understands
SYMBOL_TO_KEY = {
    'P': 'white_pawn',   'p': 'black_pawn',
    'K': 'white_king',   'k': 'black_king',
    'Q': 'white_queen',  'q': 'black_queen',
    'R': 'white_rook',   'r': 'black_rook',
    'B': 'white_bishop', 'b': 'black_bishop',
    'N': 'white_knight', 'n': 'black_knight',
}

def get_clicked_square(click_x, click_y, square_size, positions):
    '''Using the event position of a click, it calculates the square that was clicked on'''
    for pos_name, (pos_x, pos_y) in positions.items():
        if (pos_x <= click_x <= pos_x + square_size) and (pos_y <= click_y <= pos_y + square_size):
            return pos_name
    return None


class Chessboard:
    def __init__(self, color='white'):
        '''Initializes Chessboard with Pygame'''

        # Initialize variables

        self.square_size = Display.SQUARE_SIZE
        self.board_size = Display.BOARD_SIZE
        self.clock = pygame.time.Clock()

        self.pending_promotion = None
        self.promo_rects = {}

        self.past_highlights = []
        self.selected_highlights = []
        self.custom_highlights = {}
        self.selected_square = None

        self.highligh_dot_squares = []
        self.highligh_capture_squares = []

        square_size = int(self.square_size)
        center = square_size // 2

        self.dot_radius = square_size // 6
        self.dot_surf = pygame.Surface((self.dot_radius * 2, self.dot_radius * 2), pygame.SRCALPHA)
        pygame.draw.circle(self.dot_surf, (0, 0, 0, 60), (self.dot_radius, self.dot_radius), self.dot_radius)

        self.ring_thickness = max(4, square_size // 12)
        self.ring_surf = pygame.Surface((square_size, square_size), pygame.SRCALPHA)
        pygame.draw.circle(self.ring_surf, (0, 0, 0, 60), (center, center), center, width=self.ring_thickness)

        self.left_click_drag = False

        self.event_pos = (0, 0)
        self.offset_x = 0
        self.offset_y = 0

        self.turn_board = False
        self.is_frozen = False
        self.events = []
        self.play_sounds = Sounds.ENABLED
        self.sounds = {}
        self.cwd = os.path.dirname(os.path.abspath(__file__))
        
        # Start Pygame
        pygame.init()

        # Initialize board (python-chess)
        self.board = chess.Board()

        self._last_stack_len = len(self.board.move_stack)
        self._last_move = self.board.move_stack[-1] if self.board.move_stack else None
        self._last_fen = self.board.fen()

        # Initialize Pygame window
        if not Display.FULLSCREEN:
            self.SCREEN_WIDTH, self.SCREEN_HEIGHT = Display.SCREEN_WIDTH, Display.SCREEN_HEIGHT
            self.screen = pygame.display.set_mode((self.SCREEN_WIDTH, self.SCREEN_HEIGHT))
        else:
            info = pygame.display.Info()
            self.SCREEN_WIDTH, self.SCREEN_HEIGHT = info.current_w, info.current_h
            self.screen = pygame.display.set_mode((self.SCREEN_WIDTH, self.SCREEN_HEIGHT), pygame.FULLSCREEN)

        pygame.display.set_caption("Chessboard")
        icon = pygame.image.load(os.path.join(self.cwd, "resources", "icon.png"))
        pygame.display.set_icon(icon)

        # Start Chessboard
        self.set_theme()
        self._generate_board()
        if color == 'black': # If the color is black, rotate the board
            self.rotate_board()

        self.load_sounds()

    def set_theme(self, board=None, piece=None):
        self.board_style = board if board is not None else Theme.BOARD_STYLE
        self.piece_style = piece if piece is not None else Theme.PIECE_SET
        try:
            self.image = pygame.image.load(os.path.join(self.cwd, "resources", "boards", f"{self.board_style}.jpg"))
        except FileNotFoundError:
            self.image = pygame.image.load(os.path.join(self.cwd, "resources", "boards", f"{self.board_style}.png")).convert_alpha()

        self.image = pygame.transform.smoothscale(self.image, (self.board_size, self.board_size))

        piece_files = {
            "white_pawn": "wp.png",   "black_pawn": "bp.png",
            "white_king": "wk.png",   "black_king": "bk.png",
            "white_queen": "wq.png",  "black_queen": "bq.png",
            "white_rook": "wr.png",   "black_rook": "br.png",
            "white_bishop": "wb.png", "black_bishop": "bb.png",
            "white_knight": "wn.png", "black_knight": "bn.png",
        }

        self.PIECE_IMAGES = {}
        for piece_key, filename in piece_files.items():
            raw_img = pygame.image.load(os.path.join(self.cwd, "resources", "pieces", self.piece_style, filename)).convert_alpha()
            self.PIECE_IMAGES[piece_key] = pygame.transform.smoothscale(raw_img, (self.square_size, self.square_size))

    def load_sounds(self, sound_pack=Sounds.THEME):
        '''Loads .ogg sound effects from the chosen pack, with fallback if missing'''
        sounds_root = os.path.join(self.cwd, "resources", "sounds")
        pack_dir = os.path.join(sounds_root, sound_pack)

        sound_files = {
            "move": "Move.ogg",
            "capture": "Capture.ogg",
            "castle": "Castle.ogg",
            "promotion": "Promote.ogg",
            "check": "Check.ogg",
            "checkmate": "Checkmate.ogg",
            "draw": "Draw.ogg",
        }

        self.sounds = {}
        for move_type, filename in sound_files.items():
            path = os.path.join(pack_dir, filename)
            if os.path.isfile(path):
                self.sounds[move_type] = pygame.mixer.Sound(path)

    def rotate_board(self):
        '''Rotates the entire board; for example, if white was at the bottom, now it's at the top'''

        new_positions = {}
        center_x = self.SCREEN_WIDTH / 2
        center_y = self.SCREEN_HEIGHT / 2

        for square, (x, y) in self.positions.items():
            new_x = 2 * center_x - x - self.square_size
            new_y = 2 * center_y - y - self.square_size
            new_positions[square] = (new_x, new_y)

        self.positions = new_positions

    def select_piece(self, square):
        piece = self.board.piece_at(chess.parse_square(square))

        if piece:
            if piece.color == self.board.turn:
                self.selected_square = square
                self.selected_highlights = [square]

    def update(self):
        '''This function updates the board. It is the game loop. Please keep this in a while loop, or else
        your board won't be able to update and you will get a static image'''

        # Draws the board
        self._sync_move()
        self._draw()

        function_return = None
        self.events = pygame.event.get()
        # Gets Pygame events
        for event in self.events:

            # This is the turn-off switch; if update() returns 'quit', you can break the while loop
            if event.type == pygame.QUIT:
                pygame.quit()
                return 'quit' # VERY IMPORTANT

            # Doesn't allow any interactions if the board is frozen
            if not self.is_frozen:
                
                # If there is a pending promotion, the game stops and waits for the user's choice
                if self.pending_promotion:
                    if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                        for p_type, rect in self.promo_rects.items():
                            if rect.collidepoint(event.pos):
                                start_sq, end_sq = self.pending_promotion
                                move = chess.Move.from_uci(f"{start_sq}{end_sq}")
                                move.promotion = p_type
                                
                                self.board.push(move)

                                if self.turn_board:
                                    self.rotate_board()

                                self.pending_promotion = None
                                function_return = 'move'
                    continue

                # If there is a left click
                if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:

                    # Gets the square that was clicked on
                    square = get_clicked_square(event.pos[0], event.pos[1], self.square_size, self.positions)
                    self.event_pos = event.pos

                    if square:
                        piece = self.board.piece_at(chess.parse_square(square))

                        # If we already have a selected piece, we try to move it
                        if self.selected_square and self._check_move(self.selected_square, square) is True:

                            # If the board is supposed to turn after every move
                            if self.turn_board:
                                self.rotate_board()
                            function_return = 'move'

                        # If we don't have a selected piece, we try to select this one
                        elif piece and piece.color == self.board.turn:
                            # We select it
                            self.select_piece(square)

                            # We get ready to drag the piece
                            self.offset_x = 0
                            self.offset_y = 0
                            self.left_click_drag = True
                        else:
                            self.selected_highlights = []
                            self.selected_square = None


                # If the event is moving your mouse
                elif event.type == pygame.MOUSEMOTION:

                    # If left drag is True, we try to drag the selected piece
                    if event.buttons[0] == 1 and self.left_click_drag and self.selected_square:
                        self.offset_x = event.pos[0] - self.event_pos[0]
                        self.offset_y = event.pos[1] - self.event_pos[1]

                # If the left mouse button is released
                elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:

                    # If left-click drag was active, we try to make the move
                    if self.left_click_drag:
                        self.left_click_drag = False
                        end_square = get_clicked_square(event.pos[0], event.pos[1], self.square_size, self.positions)
                        self.offset_x = 0
                        self.offset_y = 0

                        if self._check_move(self.selected_square, end_square) is True:
                            if self.turn_board:
                                self.rotate_board()
                            function_return = 'move'

        # We update the screen
        pygame.display.flip()

        # We cap the FPS to the preset in config; feel free to change things there
        self.clock.tick(Display.FPS)

        if function_return:
            return function_return

    def highlight(self, position, color, alpha):
            '''Highlights a square on the board'''
            self.custom_highlights[position] = (color, alpha)

    def unhighlight(self, position):
        '''Unhighlights a square on the board'''
        self.custom_highlights.pop(position, None)

    def highlight_all(self, color, alpha):
        '''Highlights all squares on the board'''
        for key in self.highlight_board:
            self.custom_highlights[key] = (color, alpha)

    def unhighlight_all(self):
        '''Unhighlights all squares on the board'''
        self.custom_highlights.clear()

    def _generate_board(self):
        positions = {}
        for row in range(1, 9):
            for col, times in zip("abcdefgh", range(8)):
                letter = col + str(row)
                x = (self.SCREEN_WIDTH // 2 - 4 * self.square_size) + times * self.square_size
                y = (self.SCREEN_HEIGHT // 2 - 4 * self.square_size) + (8 - row) * self.square_size
                positions[letter] = (x, y)

        self.positions = positions
        self.highlight_board = {
            pos: pygame.Surface((int(Display.SQUARE_SIZE), int(Display.SQUARE_SIZE)), pygame.SRCALPHA)
            for pos in positions.keys()
        }

    def _check_move(self, start_sq, end_sq):
        '''This function makes the move if it is valid. If the player is about to promote, it draws a promotion window.
        DISCLAIMER: If you are trying to make a move without any GUI (when an engine moves), then use board.push()'''

        if not start_sq or not end_sq or start_sq == end_sq:
            return False

        piece = self.board.piece_at(chess.parse_square(start_sq))

        if piece and piece.piece_type == chess.PAWN and end_sq[1] in ('1', '8'):
            test_move = chess.Move.from_uci(f"{start_sq}{end_sq}q")
            if test_move in self.board.legal_moves:
                self.pending_promotion = (start_sq, end_sq)
                return 'promotion'
            return False

        move = chess.Move.from_uci(f"{start_sq}{end_sq}")
        if move in self.board.legal_moves:
            self.board.push(move)
            self.selected_highlights = []
            self.selected_square = None
            return True
        return False

    def _clear_highlight_surfaces(self):
            for key in self.highlight_board:
                self.highlight_board[key].fill((0, 0, 0, 0))

    def _draw(self):
        '''Draws the board in its current state. This is used in update(); there is no need for the user to call it'''

        # Draws the highlights
        self._clear_highlight_surfaces()
        self._draw_all_highlights()

        # Base color of the background
        self.screen.fill((0, 0, 0))

        # Draws the board
        self.screen.blit(self.image, (self.SCREEN_WIDTH / 2 - self.board_size / 2, self.SCREEN_HEIGHT / 2 - self.board_size / 2))

        for key in self.highlight_board:
            self.screen.blit(self.highlight_board[key], self.positions[key])

        # Draws all pieces with the exception of the one you are moving right now (if you are moving)
        for sq_idx, piece in self.board.piece_map().items():
            pos_name = chess.square_name(sq_idx)
            if self.left_click_drag and pos_name == self.selected_square:
                continue
            img = self.PIECE_IMAGES[SYMBOL_TO_KEY[piece.symbol()]]
            self.screen.blit(img, self.positions[pos_name])

        # Draws the piece that you are moving
        if self.left_click_drag and self.selected_square:
            piece = self.board.piece_at(chess.parse_square(self.selected_square))
            if piece:
                x = self.event_pos[0] + self.offset_x - self.square_size / 2
                y = self.event_pos[1] + self.offset_y - self.square_size / 2
                img = self.PIECE_IMAGES[SYMBOL_TO_KEY[piece.symbol()]]
                self.screen.blit(img, (x, y))

        # If there is a pending promotion, this draws the window
        self._draw_promotion_menu()

    def _draw_all_highlights(self):
        '''Draws all highlights'''
        for square, (color, alpha) in self.custom_highlights.items():
            self.highlight_board[square].fill((color[0], color[1], color[2], alpha))

        self._highlight_selected()

        self.highligh_dot_squares, self.highligh_capture_squares = self._get_legal_moves_from_square(self.selected_square)
        self._highlight_all_dot_squares()

    def _highlight_selected(self):
        '''Highlights selected pieces and the last move on the board'''

        # The selected pieces
        for square in self.selected_highlights:
            color = Highlight.SELECTED_COLOR
            alpha = Highlight.SELECTED_ALPHA
            self.highlight_board[square].fill((color[0], color[1], color[2], alpha))

        # The last move that the other player / engine made
        for square in self.past_highlights:
            color = Highlight.LAST_MOVE_COLOR
            alpha = Highlight.LAST_MOVE_ALPHA
            self.highlight_board[square].fill((color[0], color[1], color[2], alpha))

    def _highlight_all_dot_squares(self):
            '''Highlights all possible moves for the selected piece'''
            if not self.highlight_board:
                return

            center = int(self.square_size) // 2

            for square in self.highligh_dot_squares:
                self.highlight_board[square].blit(self.dot_surf, (center - self.dot_radius, center - self.dot_radius))

            for square in self.highligh_capture_squares:
                self.highlight_board[square].blit(self.ring_surf, (0, 0))

    def _draw_promotion_menu(self):
        '''Draws the promotion menu'''

        if not self.pending_promotion:
            return

        color_prefix = 'white' if self.board.turn == chess.WHITE else 'black'
        choices = ['queen', 'rook', 'bishop', 'knight']
        
        menu_w = self.square_size * 4 + 20
        menu_h = self.square_size + 20
        menu_x = (self.SCREEN_WIDTH - menu_w) // 2
        menu_y = (self.SCREEN_HEIGHT - menu_h) // 2

        pygame.draw.rect(self.screen, (40, 40, 40), (menu_x, menu_y, menu_w, menu_h), border_radius=8)
        pygame.draw.rect(self.screen, (200, 200, 200), (menu_x, menu_y, menu_w, menu_h), 2, border_radius=8)

        self.promo_rects = {}
        promo_types = [chess.QUEEN, chess.ROOK, chess.BISHOP, chess.KNIGHT]

        for i, (name, p_type) in enumerate(zip(choices, promo_types)):
            x = menu_x + 10 + i * self.square_size
            y = menu_y + 10
            rect = pygame.Rect(x, y, self.square_size, self.square_size)
            self.promo_rects[p_type] = rect
            self.screen.blit(self.PIECE_IMAGES[f"{color_prefix}_{name}"], (x, y))

    def _get_legal_moves_from_square(self, square):
        '''This function finds all legal moves from one square. This function is used
        to get all possible moves for the selected piece'''

        if square is None:
            return [], []
        legal_moves = []
        legal_captures = []
        int_square = chess.parse_square(square)
        for move in self.board.generate_legal_moves(chess.BB_SQUARES[int_square]):
            target_sq = chess.square_name(move.to_square)
            if self.board.is_capture(move):
                legal_captures.append(target_sq)
            else:
                legal_moves.append(target_sq)

        return legal_moves, legal_captures

    def _get_last_move_type(self) -> str:
        '''Returns the move type of the last pushed move for SFX.'''

        if self.board.is_checkmate():
            return 'checkmate'
        if self.board.is_stalemate() or self.board.is_game_over():
            return 'draw' 
        if self.board.is_check():
            return 'check'

        last_move = self.board.pop()
        is_capture = self.board.is_capture(last_move)
        is_castle = self.board.is_castling(last_move)
        is_promo = last_move.promotion is not None
        self.board.push(last_move)

        if is_castle:
            return 'castle'
        if is_promo:
            return 'promotion'
        if is_capture:
            return 'capture'
        return 'move'

    def _play_move_sfx(self, move_type: str) -> None:
        sound = self.sounds.get(move_type) or self.sounds.get("move")
        if sound:
            sound.play()

    def _sync_move(self):
        # Gets the current data from the move
        stack = self.board.move_stack
        current_len = len(stack)
        current_move = stack[-1] if current_len > 0 else None
        current_fen = self.board.fen()

        # If no move happened the code stops here
        if (
            current_len == self._last_stack_len
            and current_move == self._last_move
            and current_fen == self._last_fen
        ):
            return

        # Sound if one move is played
        if (
            self.play_sounds
            and current_move
            and current_len == self._last_stack_len + 1
        ):
            # Checks if the move isnt board.pop()
            prev_board = self.board.copy(stack=1)
            prev_board.pop()
            if prev_board.fen() == self._last_fen:
                move_type = self._get_last_move_type()
                self._play_move_sfx(move_type)

        # Highlights
        self.selected_square = None
        self.selected_highlights = []
        if current_move:
            self.past_highlights = [
                chess.square_name(current_move.from_square),
                chess.square_name(current_move.to_square),
            ]
        else:
            self.past_highlights = []

        # New values
        self.pending_promotion = None
        self.left_click_drag = False
        self.offset_x = 0
        self.offset_y = 0
        self._last_stack_len = current_len
        self._last_move = current_move
        self._last_fen = current_fen