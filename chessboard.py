import chess
import chess.pgn
import pygame
from config import Display, Theme, Highlight
import os


SYMBOL_TO_KEY = {
    'P': 'white_pawn',   'p': 'black_pawn',
    'K': 'white_king',   'k': 'black_king',
    'Q': 'white_queen',  'q': 'black_queen',
    'R': 'white_rook',   'r': 'black_rook',
    'B': 'white_bishop', 'b': 'black_bishop',
    'N': 'white_knight', 'n': 'black_knight',
}

def get_clicked_square(click_x, click_y, square_size, positions):
    for pos_name, (pos_x, pos_y) in positions.items():
        if (pos_x <= click_x <= pos_x + square_size) and (pos_y <= click_y <= pos_y + square_size):
            return pos_name
    return None


class Chessboard:
    def __init__(self, color='white'):
        self.past_highlights = []
        self.pending_promotion = None
        self.selected_highlights = []
        self.selected_square = None
        self.left_click_drag = False
        self.event_pos = (0, 0)
        self.offset_x = 0
        self.offset_y = 0
        self.turn_board = False
        self.promo_rects = {}
        self.square_size = Display.SQUARE_SIZE
        self.board_size = Display.BOARD_SIZE
        self.is_frozen = False
        self.cwd = os.path.dirname(os.path.abspath(__file__))
        self.highligh_dot_squares = []
        self.highligh_capture_squares = []

        pygame.init()

        self.board = chess.Board()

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

        self.set_theme()
        self.generate_board()
        self.reset()
        if color == 'black':
            self.switch_sides()

    def switch_sides(self):
        self.rotate_board()

    def turn_board_set(self, enabled):
        self.turn_board = enabled

    def push_ai_move(self, move):
        if move in self.board.legal_moves:
            start_sq = chess.square_name(move.from_square)
            end_sq = chess.square_name(move.to_square)
            self.board.push(move)
            self.past_highlights = [start_sq, end_sq]
            self.selected_highlights = []
            self.selected_square = None
            if self.turn_board:
                self.switch_sides()

    def rotate_board(self):
        new_positions = {}
        center_x = self.SCREEN_WIDTH / 2
        center_y = self.SCREEN_HEIGHT / 2

        for square, (x, y) in self.positions.items():
            new_x = 2 * center_x - x - self.square_size
            new_y = 2 * center_y - y - self.square_size
            new_positions[square] = (new_x, new_y)

        self.positions = new_positions

    def set_theme(self, board=None, piece=None):
        self.board_style = board if board is not None else Theme.BOARD_STYLE
        self.piece_style = piece if piece is not None else Theme.PIECE_SET
        try:
            self.image = pygame.image.load(os.path.join(self.cwd, "resources", "boards", f"{self.board_style}.jpg"))
        except:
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

    def generate_board(self):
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

    def try_make_move(self, start_sq, end_sq):
        if not start_sq or not end_sq or start_sq == end_sq:
            return False

        piece = self.board.piece_at(chess.parse_square(start_sq))
        if piece and piece.piece_type == chess.PAWN and end_sq[1] in ('1', '8'):
            test_move = chess.Move.from_uci(f"{start_sq}{end_sq}q")
            if test_move in self.board.legal_moves:
                self.pending_promotion = (start_sq, end_sq)
                return False
            return False

        move = chess.Move.from_uci(f"{start_sq}{end_sq}")
        if move in self.board.legal_moves:
            self.board.push(move)
            self.past_highlights = [start_sq, end_sq]
            self.selected_highlights = []
            self.selected_square = None
            return True
        return False

    def draw(self):
        self.unhighlight_all()
        self.draw_all_highlights()

        self.screen.fill((0, 0, 0))
        self.screen.blit(self.image, (self.SCREEN_WIDTH / 2 - self.board_size / 2, self.SCREEN_HEIGHT / 2 - self.board_size / 2))

        for key in self.highlight_board:
            self.screen.blit(self.highlight_board[key], self.positions[key])

        # Vykreslení všech figurek kromě té, kterou zrovna táhneš myší
        for sq_idx, piece in self.board.piece_map().items():
            pos_name = chess.square_name(sq_idx)
            if self.left_click_drag and pos_name == self.selected_square:
                continue
            img = self.PIECE_IMAGES[SYMBOL_TO_KEY[piece.symbol()]]
            self.screen.blit(img, self.positions[pos_name])

        # Vykreslení tažené figurky pod kurzorem
        if self.left_click_drag and self.selected_square:
            piece = self.board.piece_at(chess.parse_square(self.selected_square))
            if piece:
                x = self.event_pos[0] + self.offset_x - self.square_size / 2
                y = self.event_pos[1] + self.offset_y - self.square_size / 2
                img = self.PIECE_IMAGES[SYMBOL_TO_KEY[piece.symbol()]]
                self.screen.blit(img, (x, y))

        self.draw_promotion_menu()

    def draw_all_highlights(self):
        self.highlight_selected()
        self.highligh_dot_squares, self.highligh_capture_squares = self.get_legal_moves_from_square(self.selected_square)
        self.highlight_all_dot_squares()

    def update(self):
        self.draw()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                return 'quit'

            if self.pending_promotion:
                if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    for p_type, rect in self.promo_rects.items():
                        if rect.collidepoint(event.pos):
                            start_sq, end_sq = self.pending_promotion
                            move = chess.Move.from_uci(f"{start_sq}{end_sq}")
                            move.promotion = p_type
                            
                            self.board.push(move)

                            if self.turn_board:
                                self.switch_sides()

                            self.past_highlights = [start_sq, end_sq]
                            self.selected_highlights = []
                            self.selected_square = None
                            self.pending_promotion = None
                            return 'move'
                continue

            if not self.is_frozen:
                if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    square = get_clicked_square(event.pos[0], event.pos[1], self.square_size, self.positions)
                    self.event_pos = event.pos

                    if square:
                        piece = self.board.piece_at(chess.parse_square(square))

                        # Pokud už máme vybrané pole, zkusíme táhnout na nově kliknuté
                        if self.selected_square and self.try_make_move(self.selected_square, square):
                            if self.turn_board:
                                self.switch_sides()
                            return 'move'

                        # Jinak vybereme figurku, pokud patří hráči na tahu
                        if piece and piece.color == self.board.turn:
                            self.selected_square = square
                            self.selected_highlights = [square]
                            self.offset_x = 0
                            self.offset_y = 0
                            self.left_click_drag = True
                        else:
                            self.selected_square = None
                            self.selected_highlights = []

                elif event.type == pygame.MOUSEMOTION:
                    if event.buttons[0] == 1 and self.left_click_drag and self.selected_square:
                        self.offset_x = event.pos[0] - self.event_pos[0]
                        self.offset_y = event.pos[1] - self.event_pos[1]

                elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
                    if self.left_click_drag:
                        self.left_click_drag = False
                        end_square = get_clicked_square(event.pos[0], event.pos[1], self.square_size, self.positions)
                        self.offset_x = 0
                        self.offset_y = 0

                        if self.try_make_move(self.selected_square, end_square):
                            if self.turn_board:
                                self.switch_sides()
                            return 'move'

        pygame.display.flip()
        pygame.time.Clock().tick(Display.FPS)

    def highlight(self, position, color, alpha):
        self.highlight_board[position].fill((color[0], color[1], color[2], alpha))

    def unhighlight(self, position):
        self.highlight_board[position].fill((0, 0, 0, 0))

    def highlight_selected(self):
        for square in self.selected_highlights:
            self.highlight(square, Highlight.SELECTED_COLOR, Highlight.SELECTED_ALPHA)
        for square in self.past_highlights:
            self.highlight(square, Highlight.LAST_MOVE_COLOR, Highlight.LAST_MOVE_ALPHA)

    def unhighlight_all(self):
        for key in self.highlight_board:
            self.unhighlight(key)

    def highlight_all(self, color, alpha):
        for key in self.highlight_board:
            self.highlight(key, color, alpha)

    def highlight_all_dot_squares(self):
        if not self.highlight_board:
            return
        square_size = int(self.square_size)
        center = square_size // 2

        if self.highligh_dot_squares:
            dot_radius = square_size // 6
            dot_surf = pygame.Surface((dot_radius * 2, dot_radius * 2), pygame.SRCALPHA)
            pygame.draw.circle(dot_surf, (0, 0, 0, 60), (dot_radius, dot_radius), dot_radius)

            for square in self.highligh_dot_squares:
                self.highlight_board[square].blit(dot_surf, (center - dot_radius, center - dot_radius))

        if self.highligh_capture_squares:
            ring_surf = pygame.Surface((square_size, square_size), pygame.SRCALPHA)
            ring_thickness = max(4, square_size // 12)
            pygame.draw.circle(ring_surf, (0, 0, 0, 60), (center, center), center, width=ring_thickness)

            for square in self.highligh_capture_squares:
                self.highlight_board[square].blit(ring_surf, (0, 0))

    def reset(self):
        self.board.reset()
        self.past_highlights = []
        self.selected_highlights = []
        self.selected_square = None

    def draw_promotion_menu(self):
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

    def get_legal_moves_from_square(self, square):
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

gui = Chessboard("white")
board = gui.board

gui.set_theme('green', 'neo')

while True:
    if gui.update() == "quit":
        break