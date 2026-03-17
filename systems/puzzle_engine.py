"""
Puzzle Engine - implements all 6 puzzle types:
1. Math equation unlock
2. Tic Tac Toe (minimax AI)
3. Connect Four (minimax AI)
4. Pattern recognition
5. Missing object detection
6. Environmental power connections
"""
import pygame
import random
import math
import numpy as np


class PuzzleEngine:
    def __init__(self, screen, width, height):
        self.screen = screen
        self.width = width
        self.height = height
        self.active = False
        self.current_puzzle = None
        self.solved = False
        self.failed = False
        self.on_solve = None
        self.on_fail = None

        # Fonts
        self.font_large = pygame.font.SysFont("courier", 28, bold=True)
        self.font_med = pygame.font.SysFont("courier", 20, bold=True)
        self.font_small = pygame.font.SysFont("courier", 16)
        self.font_tiny = pygame.font.SysFont("courier", 13)

        # Colors
        self.BG = (10, 15, 30)
        self.PANEL = (20, 30, 55)
        self.BORDER = (0, 180, 200)
        self.TEXT = (200, 230, 255)
        self.ACCENT = (0, 255, 200)
        self.WRONG = (255, 60, 60)
        self.RIGHT = (60, 255, 120)

        # Puzzle states
        self._init_puzzle_states()

    def _init_puzzle_states(self):
        # Math puzzle
        self.math_answer = ""
        self.math_correct = 0
        self.math_equation = ""
        self.math_feedback = ""
        self.math_feedback_timer = 0

        # Tic Tac Toe
        self.ttt_board = [0] * 9  # 0=empty,1=player,2=AI
        self.ttt_turn = 1
        self.ttt_winner = 0
        self.ttt_status = "Your turn! (You are X)"
        self.ttt_game_over = False

        # Connect Four
        self.c4_board = np.zeros((6, 7), dtype=int)
        self.c4_turn = 1
        self.c4_winner = 0
        self.c4_status = "Your turn! Drop a piece (click column)"
        self.c4_game_over = False

        # Pattern puzzle
        self.pattern_seq = []
        self.pattern_answer_seq = []
        self.pattern_user_seq = []
        self.pattern_options = []
        self.pattern_feedback = ""
        self.pattern_feedback_timer = 0

        # Missing object
        self.missing_objects = []
        self.missing_original = []
        self.missing_removed = None
        self.missing_choices = []
        self.missing_feedback = ""
        self.missing_feedback_timer = 0

        # Power connections
        self.power_nodes = []
        self.power_connections = []
        self.power_required = []
        self.power_dragging = None
        self.power_feedback = ""
        self.power_solved = False

    def start_puzzle(self, puzzle_type, on_solve=None, on_fail=None):
        self._init_puzzle_states()
        self.current_puzzle = puzzle_type
        self.active = True
        self.solved = False
        self.failed = False
        self.on_solve = on_solve
        self.on_fail = on_fail

        if puzzle_type == "math":
            self._setup_math()
        elif puzzle_type == "tictactoe":
            self._setup_ttt()
        elif puzzle_type == "connect4":
            self._setup_c4()
        elif puzzle_type == "pattern":
            self._setup_pattern()
        elif puzzle_type == "missing":
            self._setup_missing()
        elif puzzle_type == "power":
            self._setup_power()

    def _setup_math(self):
        ops = ['+', '-', '*']
        op = random.choice(ops)
        if op == '+':
            a, b = random.randint(10, 50), random.randint(10, 50)
            self.math_correct = a + b
            self.math_equation = f"{a} + {b} = ?"
        elif op == '-':
            a, b = random.randint(30, 80), random.randint(1, 29)
            self.math_correct = a - b
            self.math_equation = f"{a} - {b} = ?"
        else:
            a, b = random.randint(2, 12), random.randint(2, 9)
            self.math_correct = a * b
            self.math_equation = f"{a} × {b} = ?"

    def _setup_ttt(self):
        self.ttt_board = [0] * 9
        self.ttt_turn = 1
        self.ttt_winner = 0
        self.ttt_status = "Your turn! (You are X)"
        self.ttt_game_over = False

    def _setup_c4(self):
        self.c4_board = np.zeros((6, 7), dtype=int)
        self.c4_turn = 1
        self.c4_winner = 0
        self.c4_status = "Your turn! Click a column"
        self.c4_game_over = False

    def _setup_pattern(self):
        shapes = ['circle', 'square', 'triangle', 'diamond']
        colors_list = ['red', 'blue', 'green', 'yellow']
        self.pattern_seq = []
        for _ in range(5):
            self.pattern_seq.append({'shape': random.choice(shapes),
                                     'color': random.choice(colors_list)})
        # Next in sequence
        next_item = {'shape': random.choice(shapes), 'color': random.choice(colors_list)}
        self.pattern_answer_seq = next_item
        # Create 4 options, one is correct
        self.pattern_options = [next_item]
        while len(self.pattern_options) < 4:
            opt = {'shape': random.choice(shapes), 'color': random.choice(colors_list)}
            if opt not in self.pattern_options:
                self.pattern_options.append(opt)
        random.shuffle(self.pattern_options)
        self.pattern_user_seq = []
        self.pattern_feedback = ""

    def _setup_missing(self):
        icon_types = ['gear', 'bolt', 'chip', 'wire', 'battery', 'lens', 'antenna', 'core']
        icons = random.sample(icon_types, 6)
        grid_positions = [(100 + i % 3 * 120, 200 + i // 3 * 100) for i in range(6)]
        self.missing_original = [{'type': t, 'pos': p} for t, p in zip(icons, grid_positions)]
        self.missing_removed = random.choice(self.missing_original)
        self.missing_objects = [o for o in self.missing_original if o != self.missing_removed]
        # Choices
        remaining = [t for t in icon_types if t not in [o['type'] for o in self.missing_objects]]
        choices = [self.missing_removed['type']]
        others = [t for t in icon_types if t != self.missing_removed['type']]
        choices += random.sample(others, min(3, len(others)))
        random.shuffle(choices)
        self.missing_choices = choices
        self.missing_feedback = ""

    def _setup_power(self):
        # Nodes: source, targets, switches
        self.power_nodes = [
            {'id': 0, 'type': 'source', 'x': 180, 'y': 280, 'powered': True, 'label': 'PWR'},
            {'id': 1, 'type': 'switch', 'x': 350, 'y': 200, 'powered': False, 'label': 'SW1'},
            {'id': 2, 'type': 'switch', 'x': 350, 'y': 360, 'powered': False, 'label': 'SW2'},
            {'id': 3, 'type': 'relay', 'x': 520, 'y': 280, 'powered': False, 'label': 'RLY'},
            {'id': 4, 'type': 'target', 'x': 700, 'y': 180, 'powered': False, 'label': 'DOOR'},
            {'id': 5, 'type': 'target', 'x': 700, 'y': 380, 'powered': False, 'label': 'GATE'},
        ]
        self.power_connections = []
        self.power_required = [(0, 1), (0, 2), (1, 3), (2, 3), (3, 4), (3, 5)]
        self.power_dragging = None
        self.power_drag_from = None
        self.power_feedback = ""
        self.power_solved = False

    def update(self, dt, events):
        if not self.active:
            return

        if self.math_feedback_timer > 0:
            self.math_feedback_timer -= dt
        if self.pattern_feedback_timer > 0:
            self.pattern_feedback_timer -= dt
        if self.missing_feedback_timer > 0:
            self.missing_feedback_timer -= dt

        mouse_pos = pygame.mouse.get_pos()

        for event in events:
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self.active = False
                    return

            if self.current_puzzle == "math":
                self._handle_math_event(event)
            elif self.current_puzzle == "tictactoe":
                self._handle_ttt_event(event, mouse_pos)
            elif self.current_puzzle == "connect4":
                self._handle_c4_event(event, mouse_pos)
            elif self.current_puzzle == "pattern":
                self._handle_pattern_event(event, mouse_pos)
            elif self.current_puzzle == "missing":
                self._handle_missing_event(event, mouse_pos)
            elif self.current_puzzle == "power":
                self._handle_power_event(event, mouse_pos)

        # Auto-solve callback
        if self.solved and self.on_solve:
            cb = self.on_solve
            self.on_solve = None
            cb()

    def _handle_math_event(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_RETURN:
                try:
                    val = int(self.math_answer)
                    if val == self.math_correct:
                        self.math_feedback = "CORRECT! Access granted."
                        self.math_feedback_timer = 2.0
                        self.solved = True
                    else:
                        self.math_feedback = f"Wrong! Answer was {self.math_correct}"
                        self.math_feedback_timer = 2.5
                        self.math_answer = ""
                except:
                    self.math_feedback = "Numbers only!"
                    self.math_feedback_timer = 1.5
                    self.math_answer = ""
            elif event.key == pygame.K_BACKSPACE:
                self.math_answer = self.math_answer[:-1]
            elif event.unicode.isdigit() or (event.unicode == '-' and not self.math_answer):
                if len(self.math_answer) < 8:
                    self.math_answer += event.unicode

    def _handle_ttt_event(self, event, mouse_pos):
        if self.ttt_game_over:
            if event.type == pygame.KEYDOWN and event.key == pygame.K_r:
                self._setup_ttt()
            return
        if self.ttt_turn != 1:
            return
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            # Determine cell
            ox, oy = self.width // 2 - 150, self.height // 2 - 150
            cell_size = 100
            col = (mouse_pos[0] - ox) // cell_size
            row = (mouse_pos[1] - oy) // cell_size
            if 0 <= col < 3 and 0 <= row < 3:
                idx = row * 3 + col
                if self.ttt_board[idx] == 0:
                    self.ttt_board[idx] = 1
                    winner = self._ttt_check_winner(self.ttt_board)
                    if winner:
                        self.ttt_winner = winner
                        self.ttt_game_over = True
                        self.ttt_status = "You win! Puzzle solved!" if winner == 1 else "AI wins!"
                        if winner == 1:
                            self.solved = True
                    elif 0 not in self.ttt_board:
                        self.ttt_game_over = True
                        self.ttt_status = "Draw! Try again (R)"
                    else:
                        self.ttt_turn = 2
                        self.ttt_status = "AI thinking..."
                        ai_move = self._ttt_best_move()
                        self.ttt_board[ai_move] = 2
                        winner = self._ttt_check_winner(self.ttt_board)
                        if winner:
                            self.ttt_winner = winner
                            self.ttt_game_over = True
                            self.ttt_status = "AI wins! Try again (R)"
                        elif 0 not in self.ttt_board:
                            self.ttt_game_over = True
                            self.ttt_status = "Draw! Try again (R)"
                        else:
                            self.ttt_turn = 1
                            self.ttt_status = "Your turn! (You are X)"

    def _ttt_check_winner(self, board):
        wins = [(0,1,2),(3,4,5),(6,7,8),(0,3,6),(1,4,7),(2,5,8),(0,4,8),(2,4,6)]
        for a, b, c in wins:
            if board[a] and board[a] == board[b] == board[c]:
                return board[a]
        return 0

    def _ttt_minimax(self, board, is_max, alpha=-1000, beta=1000):
        winner = self._ttt_check_winner(board)
        if winner == 2: return 10
        if winner == 1: return -10
        if 0 not in board: return 0
        if is_max:
            best = -1000
            for i in range(9):
                if board[i] == 0:
                    board[i] = 2
                    best = max(best, self._ttt_minimax(board, False, alpha, beta))
                    board[i] = 0
                    alpha = max(alpha, best)
                    if beta <= alpha: break
            return best
        else:
            best = 1000
            for i in range(9):
                if board[i] == 0:
                    board[i] = 1
                    best = min(best, self._ttt_minimax(board, True, alpha, beta))
                    board[i] = 0
                    beta = min(beta, best)
                    if beta <= alpha: break
            return best

    def _ttt_best_move(self):
        best_val, best_move = -1000, 0
        for i in range(9):
            if self.ttt_board[i] == 0:
                self.ttt_board[i] = 2
                val = self._ttt_minimax(self.ttt_board, False)
                self.ttt_board[i] = 0
                if val > best_val:
                    best_val, best_move = val, i
        return best_move

    def _handle_c4_event(self, event, mouse_pos):
        if self.c4_game_over:
            if event.type == pygame.KEYDOWN and event.key == pygame.K_r:
                self._setup_c4()
            return
        if self.c4_turn != 1:
            return
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            ox = self.width // 2 - 175
            cell = 50
            col = (mouse_pos[0] - ox) // cell
            if 0 <= col < 7:
                row = self._c4_drop(self.c4_board, col, 1)
                if row >= 0:
                    winner = self._c4_check_winner(self.c4_board)
                    if winner:
                        self.c4_winner = winner
                        self.c4_game_over = True
                        self.c4_status = "You win! Puzzle solved!" if winner == 1 else "AI wins! Try again (R)"
                        if winner == 1:
                            self.solved = True
                    elif np.all(self.c4_board != 0):
                        self.c4_game_over = True
                        self.c4_status = "Draw! Try again (R)"
                    else:
                        self.c4_turn = 2
                        ai_col = self._c4_best_move()
                        self._c4_drop(self.c4_board, ai_col, 2)
                        winner = self._c4_check_winner(self.c4_board)
                        if winner:
                            self.c4_winner = winner
                            self.c4_game_over = True
                            self.c4_status = "AI wins! Try again (R)"
                        elif np.all(self.c4_board != 0):
                            self.c4_game_over = True
                            self.c4_status = "Draw! Try again (R)"
                        else:
                            self.c4_turn = 1
                            self.c4_status = "Your turn! Click a column"

    def _c4_drop(self, board, col, player):
        for row in range(5, -1, -1):
            if board[row][col] == 0:
                board[row][col] = player
                return row
        return -1

    def _c4_check_winner(self, board):
        for r in range(6):
            for c in range(7):
                p = board[r][c]
                if p == 0: continue
                if c + 3 < 7 and all(board[r][c+i] == p for i in range(4)): return p
                if r + 3 < 6 and all(board[r+i][c] == p for i in range(4)): return p
                if r+3 < 6 and c+3 < 7 and all(board[r+i][c+i] == p for i in range(4)): return p
                if r+3 < 6 and c-3 >= 0 and all(board[r+i][c-i] == p for i in range(4)): return p
        return 0

    def _c4_score_window(self, window, player):
        opp = 1 if player == 2 else 2
        score = 0
        if window.count(player) == 4: score += 100
        elif window.count(player) == 3 and window.count(0) == 1: score += 5
        elif window.count(player) == 2 and window.count(0) == 2: score += 2
        if window.count(opp) == 3 and window.count(0) == 1: score -= 4
        return score

    def _c4_score_position(self, board, player):
        score = 0
        center = [int(board[r][3]) for r in range(6)]
        score += center.count(player) * 3
        for r in range(6):
            row_arr = list(board[r])
            for c in range(4):
                score += self._c4_score_window(row_arr[c:c+4], player)
        for c in range(7):
            col_arr = [int(board[r][c]) for r in range(6)]
            for r in range(3):
                score += self._c4_score_window(col_arr[r:r+4], player)
        for r in range(3):
            for c in range(4):
                score += self._c4_score_window([int(board[r+i][c+i]) for i in range(4)], player)
        for r in range(3):
            for c in range(3, 7):
                score += self._c4_score_window([int(board[r+i][c-i]) for i in range(4)], player)
        return score

    def _c4_minimax(self, board, depth, alpha, beta, maximizing):
        winner = self._c4_check_winner(board)
        if winner == 2: return 10000
        if winner == 1: return -10000
        if np.all(board != 0) or depth == 0:
            return self._c4_score_position(board, 2)
        valid = [c for c in range(7) if board[0][c] == 0]
        if maximizing:
            val = -99999
            for col in valid:
                b2 = board.copy()
                self._c4_drop(b2, col, 2)
                val = max(val, self._c4_minimax(b2, depth-1, alpha, beta, False))
                alpha = max(alpha, val)
                if alpha >= beta: break
            return val
        else:
            val = 99999
            for col in valid:
                b2 = board.copy()
                self._c4_drop(b2, col, 1)
                val = min(val, self._c4_minimax(b2, depth-1, alpha, beta, True))
                beta = min(beta, val)
                if alpha >= beta: break
            return val

    def _c4_best_move(self):
        valid = [c for c in range(7) if self.c4_board[0][c] == 0]
        best_col, best_val = valid[0], -99999
        for col in valid:
            b2 = self.c4_board.copy()
            self._c4_drop(b2, col, 2)
            val = self._c4_minimax(b2, 4, -99999, 99999, False)
            if val > best_val:
                best_val, best_col = val, col
        return best_col

    def _handle_pattern_event(self, event, mouse_pos):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            # Check option buttons
            ox = self.width // 2 - 200
            oy = self.height - 150
            for i, opt in enumerate(self.pattern_options):
                bx = ox + i * 105
                br = pygame.Rect(bx, oy, 95, 70)
                if br.collidepoint(mouse_pos):
                    if opt == self.pattern_answer_seq:
                        self.pattern_feedback = "Correct! Pattern solved!"
                        self.pattern_feedback_timer = 2.0
                        self.solved = True
                    else:
                        self.pattern_feedback = "Wrong pattern! Try again."
                        self.pattern_feedback_timer = 2.0
                        self._setup_pattern()

    def _handle_missing_event(self, event, mouse_pos):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            ox = self.width // 2 - 200
            oy = self.height - 120
            for i, choice in enumerate(self.missing_choices):
                bx = ox + i * 105
                br = pygame.Rect(bx, oy, 95, 50)
                if br.collidepoint(mouse_pos):
                    if choice == self.missing_removed['type']:
                        self.missing_feedback = "Correct! Missing item found!"
                        self.missing_feedback_timer = 2.0
                        self.solved = True
                    else:
                        self.missing_feedback = "Wrong! That wasn't missing."
                        self.missing_feedback_timer = 2.0

    def _handle_power_event(self, event, mouse_pos):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            # Find clicked node
            for node in self.power_nodes:
                nx = self.width // 2 - 300 + node['x']
                ny = self.height // 2 - 150 + node['y']
                if math.dist(mouse_pos, (nx, ny)) < 22:
                    self.power_drag_from = node['id']
                    break

        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            if self.power_drag_from is not None:
                for node in self.power_nodes:
                    nx = self.width // 2 - 300 + node['x']
                    ny = self.height // 2 - 150 + node['y']
                    if math.dist(mouse_pos, (nx, ny)) < 22 and node['id'] != self.power_drag_from:
                        conn = (min(self.power_drag_from, node['id']),
                                max(self.power_drag_from, node['id']))
                        if conn in self.power_required and conn not in self.power_connections:
                            self.power_connections.append(conn)
                            self.power_feedback = f"Connected! {len(self.power_connections)}/{len(self.power_required)}"
                            self._update_power()
                            if len(self.power_connections) == len(self.power_required):
                                self.power_solved = True
                                self.solved = True
                        elif conn not in self.power_required:
                            self.power_feedback = "Invalid connection!"
                        break
                self.power_drag_from = None

    def _update_power(self):
        for node in self.power_nodes:
            node['powered'] = node['type'] == 'source'
        for conn in self.power_connections:
            n1 = next(n for n in self.power_nodes if n['id'] == conn[0])
            n2 = next(n for n in self.power_nodes if n['id'] == conn[1])
            if n1['powered'] or n2['powered']:
                n1['powered'] = True
                n2['powered'] = True

    def draw(self):
        if not self.active:
            return

        # Dimmed overlay
        overlay = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        self.screen.blit(overlay, (0, 0))

        if self.current_puzzle == "math":
            self._draw_math()
        elif self.current_puzzle == "tictactoe":
            self._draw_ttt()
        elif self.current_puzzle == "connect4":
            self._draw_c4()
        elif self.current_puzzle == "pattern":
            self._draw_pattern()
        elif self.current_puzzle == "missing":
            self._draw_missing()
        elif self.current_puzzle == "power":
            self._draw_power()

        # ESC hint
        esc = self.font_tiny.render("ESC - close puzzle", True, (80, 80, 100))
        self.screen.blit(esc, (10, self.height - 25))

    # ─────────────────────────────────────────────────────────
    #  DRAW: MATH
    # ─────────────────────────────────────────────────────────
    def _draw_math(self):
        pw, ph = 500, 300
        px = self.width // 2 - pw // 2
        py = self.height // 2 - ph // 2
        pygame.draw.rect(self.screen, self.PANEL, (px, py, pw, ph), border_radius=12)
        pygame.draw.rect(self.screen, self.BORDER, (px, py, pw, ph), 2, border_radius=12)

        title = self.font_large.render("[ SYSTEM LOCK - MATH CIPHER ]", True, self.ACCENT)
        self.screen.blit(title, (self.width//2 - title.get_width()//2, py + 20))

        desc = self.font_small.render("Solve the equation to unlock the door:", True, self.TEXT)
        self.screen.blit(desc, (self.width//2 - desc.get_width()//2, py + 65))

        eq = self.font_large.render(self.math_equation, True, (255, 220, 100))
        self.screen.blit(eq, (self.width//2 - eq.get_width()//2, py + 100))

        # Input box
        bx = self.width//2 - 100
        by = py + 160
        pygame.draw.rect(self.screen, (5, 20, 40), (bx, by, 200, 44), border_radius=6)
        pygame.draw.rect(self.screen, self.BORDER, (bx, by, 200, 44), 2, border_radius=6)
        cursor = "|" if pygame.time.get_ticks() % 800 < 400 else ""
        ans_surf = self.font_large.render(self.math_answer + cursor, True, (255, 255, 255))
        self.screen.blit(ans_surf, (bx + 10, by + 8))

        hint = self.font_tiny.render("Type answer → ENTER to confirm", True, (100, 120, 160))
        self.screen.blit(hint, (self.width//2 - hint.get_width()//2, py + 215))

        if self.math_feedback_timer > 0:
            color = self.RIGHT if "CORRECT" in self.math_feedback else self.WRONG
            fb = self.font_med.render(self.math_feedback, True, color)
            self.screen.blit(fb, (self.width//2 - fb.get_width()//2, py + 248))

    # ─────────────────────────────────────────────────────────
    #  DRAW: TIC TAC TOE
    # ─────────────────────────────────────────────────────────
    def _draw_ttt(self):
        ox, oy = self.width // 2 - 150, self.height // 2 - 170
        cell_size = 100

        title = self.font_large.render("[ TIC TAC TOE - BEAT THE AI ]", True, self.ACCENT)
        self.screen.blit(title, (self.width//2 - title.get_width()//2, oy - 30))

        # Grid
        for i in range(1, 3):
            pygame.draw.line(self.screen, self.BORDER,
                             (ox + i * cell_size, oy), (ox + i * cell_size, oy + 300), 3)
            pygame.draw.line(self.screen, self.BORDER,
                             (ox, oy + i * cell_size), (ox + 300, oy + i * cell_size), 3)

        # Pieces
        for i, cell in enumerate(self.ttt_board):
            col = i % 3
            row = i // 3
            cx = ox + col * cell_size + cell_size // 2
            cy = oy + row * cell_size + cell_size // 2
            if cell == 1:  # Player X
                pygame.draw.line(self.screen, (100, 200, 255), (cx-30, cy-30), (cx+30, cy+30), 5)
                pygame.draw.line(self.screen, (100, 200, 255), (cx+30, cy-30), (cx-30, cy+30), 5)
            elif cell == 2:  # AI O
                pygame.draw.circle(self.screen, (255, 100, 100), (cx, cy), 35, 5)

        status = self.font_med.render(self.ttt_status, True,
                                      self.RIGHT if "win" in self.ttt_status.lower() else self.TEXT)
        self.screen.blit(status, (self.width//2 - status.get_width()//2, oy + 315))

        if self.ttt_game_over:
            hint = self.font_small.render("Press R to restart", True, (150, 150, 200))
            self.screen.blit(hint, (self.width//2 - hint.get_width()//2, oy + 345))

    # ─────────────────────────────────────────────────────────
    #  DRAW: CONNECT FOUR
    # ─────────────────────────────────────────────────────────
    def _draw_c4(self):
        ox = self.width // 2 - 175
        oy = self.height // 2 - 180
        cell = 50

        title = self.font_large.render("[ CONNECT FOUR - BEAT THE AI ]", True, self.ACCENT)
        self.screen.blit(title, (self.width//2 - title.get_width()//2, oy - 35))

        # Board background
        pygame.draw.rect(self.screen, (30, 50, 120),
                         (ox, oy, 7 * cell, 6 * cell), border_radius=8)

        for r in range(6):
            for c in range(7):
                cx = ox + c * cell + cell // 2
                cy = oy + r * cell + cell // 2
                val = self.c4_board[r][c]
                if val == 0:
                    pygame.draw.circle(self.screen, (10, 20, 50), (cx, cy), 20)
                elif val == 1:
                    pygame.draw.circle(self.screen, (255, 220, 50), (cx, cy), 20)
                    pygame.draw.circle(self.screen, (255, 255, 150), (cx, cy), 10)
                else:
                    pygame.draw.circle(self.screen, (255, 60, 60), (cx, cy), 20)
                    pygame.draw.circle(self.screen, (255, 150, 150), (cx, cy), 10)

        pygame.draw.rect(self.screen, self.BORDER,
                         (ox, oy, 7 * cell, 6 * cell), 2, border_radius=8)

        # Legend
        pygame.draw.circle(self.screen, (255, 220, 50), (ox - 40, oy + 20), 10)
        lbl = self.font_tiny.render("You", True, self.TEXT)
        self.screen.blit(lbl, (ox - 28, oy + 13))
        pygame.draw.circle(self.screen, (255, 60, 60), (ox - 40, oy + 45), 10)
        lbl2 = self.font_tiny.render("AI", True, self.TEXT)
        self.screen.blit(lbl2, (ox - 28, oy + 38))

        status = self.font_med.render(self.c4_status, True,
                                      self.RIGHT if "win" in self.c4_status.lower() and "AI" not in self.c4_status else self.TEXT)
        self.screen.blit(status, (self.width//2 - status.get_width()//2, oy + 6 * cell + 15))

        if self.c4_game_over:
            hint = self.font_small.render("Press R to restart", True, (150, 150, 200))
            self.screen.blit(hint, (self.width//2 - hint.get_width()//2, oy + 6 * cell + 42))

    # ─────────────────────────────────────────────────────────
    #  DRAW: PATTERN
    # ─────────────────────────────────────────────────────────
    def _draw_pattern(self):
        pw, ph = 700, 380
        px = self.width // 2 - pw // 2
        py = self.height // 2 - ph // 2

        pygame.draw.rect(self.screen, self.PANEL, (px, py, pw, ph), border_radius=12)
        pygame.draw.rect(self.screen, self.BORDER, (px, py, pw, ph), 2, border_radius=12)

        title = self.font_large.render("[ PATTERN RECOGNITION ]", True, self.ACCENT)
        self.screen.blit(title, (self.width//2 - title.get_width()//2, py + 15))

        desc = self.font_small.render("What comes NEXT in the sequence?", True, self.TEXT)
        self.screen.blit(desc, (self.width//2 - desc.get_width()//2, py + 55))

        # Draw sequence
        seq_ox = px + 40
        seq_oy = py + 90
        for i, item in enumerate(self.pattern_seq):
            self._draw_shape(seq_ox + i * 115, seq_oy, item['shape'], item['color'], 40)
        # Arrow and question mark
        arr = self.font_large.render("→ ?", True, (200, 200, 100))
        self.screen.blit(arr, (seq_ox + 5 * 115, seq_oy + 15))

        # Options
        opt_label = self.font_small.render("Choose the next item:", True, self.TEXT)
        self.screen.blit(opt_label, (px + 20, py + 185))

        opt_ox = self.width // 2 - 200
        opt_oy = py + 215
        mouse_pos = pygame.mouse.get_pos()
        for i, opt in enumerate(self.pattern_options):
            bx = opt_ox + i * 110
            br = pygame.Rect(bx, opt_oy, 100, 80)
            hover = br.collidepoint(mouse_pos)
            pygame.draw.rect(self.screen, (35, 55, 80) if hover else (20, 35, 60), br, border_radius=8)
            pygame.draw.rect(self.screen, self.ACCENT if hover else self.BORDER, br, 2, border_radius=8)
            self._draw_shape(bx + 50, opt_oy + 30, opt['shape'], opt['color'], 25)
            lbl = self.font_tiny.render(f"{opt['color'][:3]} {opt['shape'][:3]}", True, (150, 200, 255))
            self.screen.blit(lbl, (bx + 50 - lbl.get_width()//2, opt_oy + 60))

        if self.pattern_feedback_timer > 0:
            color = self.RIGHT if "Correct" in self.pattern_feedback else self.WRONG
            fb = self.font_med.render(self.pattern_feedback, True, color)
            self.screen.blit(fb, (self.width//2 - fb.get_width()//2, py + ph - 40))

    def _draw_shape(self, cx, cy, shape, color_name, size):
        colors = {
            'red': (255, 80, 80), 'blue': (80, 120, 255),
            'green': (80, 220, 80), 'yellow': (255, 220, 50)
        }
        c = colors.get(color_name, (200, 200, 200))
        if shape == 'circle':
            pygame.draw.circle(self.screen, c, (cx, cy), size)
        elif shape == 'square':
            pygame.draw.rect(self.screen, c, (cx - size, cy - size, size*2, size*2))
        elif shape == 'triangle':
            pts = [(cx, cy - size), (cx - size, cy + size), (cx + size, cy + size)]
            pygame.draw.polygon(self.screen, c, pts)
        elif shape == 'diamond':
            pts = [(cx, cy - size), (cx + size, cy), (cx, cy + size), (cx - size, cy)]
            pygame.draw.polygon(self.screen, c, pts)

    # ─────────────────────────────────────────────────────────
    #  DRAW: MISSING OBJECT
    # ─────────────────────────────────────────────────────────
    def _draw_missing(self):
        pw, ph = 700, 420
        px = self.width // 2 - pw // 2
        py = self.height // 2 - ph // 2

        pygame.draw.rect(self.screen, self.PANEL, (px, py, pw, ph), border_radius=12)
        pygame.draw.rect(self.screen, self.BORDER, (px, py, pw, ph), 2, border_radius=12)

        title = self.font_large.render("[ MISSING COMPONENT DETECTOR ]", True, self.ACCENT)
        self.screen.blit(title, (self.width//2 - title.get_width()//2, py + 15))

        desc = self.font_small.render("One component is missing from the schematic. Which one?", True, self.TEXT)
        self.screen.blit(desc, (self.width//2 - desc.get_width()//2, py + 55))

        # Draw present objects
        for obj in self.missing_objects:
            ox = px + obj['pos'][0] - 350 + pw // 2
            oy_obj = py + obj['pos'][1] - 150 + 120
            self._draw_tech_icon(ox, oy_obj, obj['type'], 30, (80, 150, 200))

        # Choices
        ch_label = self.font_small.render("What's missing? Click to select:", True, self.TEXT)
        self.screen.blit(ch_label, (px + 20, py + ph - 100))

        ch_ox = px + 50
        ch_oy = py + ph - 70
        mouse_pos = pygame.mouse.get_pos()
        for i, choice in enumerate(self.missing_choices):
            bx = ch_ox + i * 155
            br = pygame.Rect(bx, ch_oy, 140, 50)
            hover = br.collidepoint(mouse_pos)
            pygame.draw.rect(self.screen, (35, 55, 80) if hover else (20, 35, 60), br, border_radius=6)
            pygame.draw.rect(self.screen, self.ACCENT if hover else self.BORDER, br, 2, border_radius=6)
            self._draw_tech_icon(bx + 22, ch_oy + 25, choice, 16, (200, 230, 255))
            lbl = self.font_tiny.render(choice.upper(), True, (200, 230, 255))
            self.screen.blit(lbl, (bx + 45, ch_oy + 18))

        if self.missing_feedback_timer > 0:
            color = self.RIGHT if "Correct" in self.missing_feedback else self.WRONG
            fb = self.font_med.render(self.missing_feedback, True, color)
            self.screen.blit(fb, (self.width//2 - fb.get_width()//2, py + ph + 5))

    def _draw_tech_icon(self, cx, cy, icon_type, size, color):
        s = size
        if icon_type == 'gear':
            pygame.draw.circle(self.screen, color, (cx, cy), s, 2)
            for a in range(0, 360, 45):
                r = math.radians(a)
                pygame.draw.line(self.screen, color,
                                 (cx + int(math.cos(r) * s), cy + int(math.sin(r) * s)),
                                 (cx + int(math.cos(r) * (s + 6)), cy + int(math.sin(r) * (s + 6))), 3)
        elif icon_type == 'bolt':
            pts = [(cx, cy - s), (cx - s//2, cy), (cx, cy), (cx, cy + s)]
            pygame.draw.lines(self.screen, color, False, pts, 3)
        elif icon_type == 'chip':
            pygame.draw.rect(self.screen, color, (cx - s, cy - s, s*2, s*2), 2)
            for i in range(-2, 3):
                pygame.draw.line(self.screen, color, (cx + i*5, cy - s), (cx + i*5, cy - s - 5), 2)
                pygame.draw.line(self.screen, color, (cx + i*5, cy + s), (cx + i*5, cy + s + 5), 2)
        elif icon_type == 'wire':
            pygame.draw.line(self.screen, color, (cx - s, cy), (cx + s, cy), 3)
            pygame.draw.circle(self.screen, color, (cx - s, cy), 4)
            pygame.draw.circle(self.screen, color, (cx + s, cy), 4)
        elif icon_type == 'battery':
            pygame.draw.rect(self.screen, color, (cx - s, cy - s//2, s*2 - 4, s), 2)
            pygame.draw.rect(self.screen, color, (cx + s - 4, cy - s//4, 4, s//2))
        elif icon_type == 'lens':
            pygame.draw.circle(self.screen, color, (cx, cy), s, 2)
            pygame.draw.line(self.screen, color,
                             (cx + int(s * 0.7), cy + int(s * 0.7)),
                             (cx + s + 4, cy + s + 4), 3)
        elif icon_type == 'antenna':
            pygame.draw.line(self.screen, color, (cx, cy), (cx, cy - s), 3)
            pygame.draw.line(self.screen, color, (cx, cy - s), (cx - s//2, cy - s//2), 2)
            pygame.draw.line(self.screen, color, (cx, cy - s), (cx + s//2, cy - s//2), 2)
        elif icon_type == 'core':
            pygame.draw.circle(self.screen, color, (cx, cy), s, 2)
            pygame.draw.circle(self.screen, color, (cx, cy), s//2, 2)
            pygame.draw.circle(self.screen, color, (cx, cy), 3)

    # ─────────────────────────────────────────────────────────
    #  DRAW: POWER CONNECTIONS
    # ─────────────────────────────────────────────────────────
    def _draw_power(self):
        pw, ph = 720, 440
        px = self.width // 2 - pw // 2
        py = self.height // 2 - ph // 2

        pygame.draw.rect(self.screen, self.PANEL, (px, py, pw, ph), border_radius=12)
        pygame.draw.rect(self.screen, self.BORDER, (px, py, pw, ph), 2, border_radius=12)

        title = self.font_large.render("[ POWER GRID RESTORE ]", True, self.ACCENT)
        self.screen.blit(title, (self.width//2 - title.get_width()//2, py + 15))

        desc = self.font_small.render("Drag between nodes to connect the power grid!", True, self.TEXT)
        self.screen.blit(desc, (self.width//2 - desc.get_width()//2, py + 50))

        base_x = px + 50
        base_y = py + 80

        # Draw connections
        for conn in self.power_connections:
            n1 = next(n for n in self.power_nodes if n['id'] == conn[0])
            n2 = next(n for n in self.power_nodes if n['id'] == conn[1])
            x1 = base_x + n1['x']
            y1 = base_y + n1['y']
            x2 = base_x + n2['x']
            y2 = base_y + n2['y']
            pygame.draw.line(self.screen, (0, 255, 150), (x1, y1), (x2, y2), 3)
            # Power flow animation
            t = pygame.time.get_ticks() * 0.003
            for f in range(3):
                frac = (t + f * 0.33) % 1.0
                fx = x1 + (x2 - x1) * frac
                fy = y1 + (y2 - y1) * frac
                pygame.draw.circle(self.screen, (200, 255, 200), (int(fx), int(fy)), 4)

        # Drag line
        if self.power_drag_from is not None:
            n1 = next(n for n in self.power_nodes if n['id'] == self.power_drag_from)
            x1 = base_x + n1['x']
            y1 = base_y + n1['y']
            mouse = pygame.mouse.get_pos()
            pygame.draw.line(self.screen, (150, 255, 150), (x1, y1), mouse, 2)

        # Draw nodes
        for node in self.power_nodes:
            nx = base_x + node['x']
            ny = base_y + node['y']
            powered = node['powered']
            ntype = node['type']

            if ntype == 'source':
                color = (255, 220, 50) if powered else (100, 80, 20)
                size = 24
            elif ntype == 'target':
                color = (50, 255, 100) if powered else (20, 80, 40)
                size = 22
            else:
                color = (100, 180, 255) if powered else (40, 70, 100)
                size = 18

            pygame.draw.circle(self.screen, color, (nx, ny), size)
            pygame.draw.circle(self.screen, (200, 240, 255), (nx, ny), size, 2)

            lbl = self.font_tiny.render(node['label'], True, (0, 0, 0) if powered else (180, 180, 180))
            self.screen.blit(lbl, (nx - lbl.get_width()//2, ny - lbl.get_height()//2))

        # Progress
        prog = self.font_med.render(
            f"Connections: {len(self.power_connections)} / {len(self.power_required)}",
            True, self.ACCENT
        )
        self.screen.blit(prog, (self.width//2 - prog.get_width()//2, py + ph - 60))

        if self.power_feedback:
            color = self.RIGHT if "Connected" in self.power_feedback else self.WRONG
            fb = self.font_small.render(self.power_feedback, True, color)
            self.screen.blit(fb, (self.width//2 - fb.get_width()//2, py + ph - 30))

        if self.power_solved:
            done = self.font_large.render("POWER RESTORED! Puzzle solved!", True, self.RIGHT)
            self.screen.blit(done, (self.width//2 - done.get_width()//2, py + ph - 30))
