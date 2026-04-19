import tkinter as tk
from tkinter import font as tkfont
import math
import time
import threading
import random

# ── Constants ──────────────────────────────────────────────────────────────────
ROWS, COLS = 6, 7
EMPTY, PLAYER, AI = 0, 1, 2
DEPTH = 5  # Minimax depth

# ── Palette ────────────────────────────────────────────────────────────────────
BG         = "#0a0a14"
GRID_BG    = "#0d1b3e"
GRID_LINE  = "#1a2d5a"
CELL_EMPTY = "#06091a"
P_COLOR    = "#ff4d6d"   # Player – vivid crimson-pink
P_GLOW     = "#ff8fa3"
AI_COLOR   = "#00e5ff"   # AI – electric cyan
AI_GLOW    = "#80f0ff"
WIN_COLOR  = "#ffd700"
TEXT_MAIN  = "#e0e8ff"
TEXT_DIM   = "#4a5580"
ACCENT     = "#7b2fff"
PANEL_BG   = "#0f1628"
BTN_BG     = "#1a2550"
BTN_HOV    = "#2a3a70"

CELL_SIZE  = 60
PAD        = 10
RADIUS     = 20
BOARD_W    = COLS * CELL_SIZE + 2 * PAD
BOARD_H    = ROWS * CELL_SIZE + 2 * PAD
DROP_H     = 50 # arrow/preview row height

# ══════════════════════════════════════════════════════════════════════════════
#  MINIMAX  ENGINE
# ══════════════════════════════════════════════════════════════════════════════

def valid_cols(board):
    return [c for c in range(COLS) if board[0][c] == EMPTY]

def drop_piece(board, col, piece):
    for r in range(ROWS - 1, -1, -1):
        if board[r][col] == EMPTY:
            board[r][col] = piece
            return r
    return -1

def is_winning(board, piece):
    # horizontal
    for r in range(ROWS):
        for c in range(COLS - 3):
            if all(board[r][c+i] == piece for i in range(4)):
                return True
    # vertical
    for r in range(ROWS - 3):
        for c in range(COLS):
            if all(board[r+i][c] == piece for i in range(4)):
                return True
    # diagonal /
    for r in range(3, ROWS):
        for c in range(COLS - 3):
            if all(board[r-i][c+i] == piece for i in range(4)):
                return True
    # diagonal \
    for r in range(ROWS - 3):
        for c in range(COLS - 3):
            if all(board[r+i][c+i] == piece for i in range(4)):
                return True
    return False

def get_winning_cells(board, piece):
    cells = []
    for r in range(ROWS):
        for c in range(COLS - 3):
            if all(board[r][c+i] == piece for i in range(4)):
                cells += [(r, c+i) for i in range(4)]
    for r in range(ROWS - 3):
        for c in range(COLS):
            if all(board[r+i][c] == piece for i in range(4)):
                cells += [(r+i, c) for i in range(4)]
    for r in range(3, ROWS):
        for c in range(COLS - 3):
            if all(board[r-i][c+i] == piece for i in range(4)):
                cells += [(r-i, c+i) for i in range(4)]
    for r in range(ROWS - 3):
        for c in range(COLS - 3):
            if all(board[r+i][c+i] == piece for i in range(4)):
                cells += [(r+i, c+i) for i in range(4)]
    return list(set(cells))

def score_window(window, piece):
    opp = PLAYER if piece == AI else AI
    score = 0
    pc = window.count(piece); ec = window.count(EMPTY); oc = window.count(opp)
    if pc == 4: score += 100
    elif pc == 3 and ec == 1: score += 5
    elif pc == 2 and ec == 2: score += 2
    if oc == 3 and ec == 1: score -= 4
    return score

def heuristic(board, piece):
    score = 0
    # centre column
    col_arr = [board[r][COLS//2] for r in range(ROWS)]
    score += col_arr.count(piece) * 3
    # horizontal
    for r in range(ROWS):
        for c in range(COLS - 3):
            score += score_window([board[r][c+i] for i in range(4)], piece)
    # vertical
    for r in range(ROWS - 3):
        for c in range(COLS):
            score += score_window([board[r+i][c] for i in range(4)], piece)
    # diagonals
    for r in range(3, ROWS):
        for c in range(COLS - 3):
            score += score_window([board[r-i][c+i] for i in range(4)], piece)
    for r in range(ROWS - 3):
        for c in range(COLS - 3):
            score += score_window([board[r+i][c+i] for i in range(4)], piece)
    return score

def is_terminal(board):
    return is_winning(board, PLAYER) or is_winning(board, AI) or not valid_cols(board)

def minimax(board, depth, alpha, beta, maximising):
    vc = valid_cols(board)
    terminal = is_terminal(board)
    if depth == 0 or terminal:
        if terminal:
            if is_winning(board, AI): return (None, 1_000_000)
            if is_winning(board, PLAYER): return (None, -1_000_000)
            return (None, 0)
        return (None, heuristic(board, AI))

    if maximising:
        best = (None, -math.inf)
        # prefer centre
        order = sorted(vc, key=lambda c: -abs(c - COLS//2) * -1)
        for col in order:
            tmp = [row[:] for row in board]
            drop_piece(tmp, col, AI)
            _, val = minimax(tmp, depth-1, alpha, beta, False)
            if val > best[1]:
                best = (col, val)
            alpha = max(alpha, val)
            if alpha >= beta: break
        return best
    else:
        best = (None, math.inf)
        order = sorted(vc, key=lambda c: -abs(c - COLS//2) * -1)
        for col in order:
            tmp = [row[:] for row in board]
            drop_piece(tmp, col, PLAYER)
            _, val = minimax(tmp, depth-1, alpha, beta, True)
            if val < best[1]:
                best = (col, val)
            beta = min(beta, val)
            if alpha >= beta: break
        return best

# ══════════════════════════════════════════════════════════════════════════════
#  GUI
# ══════════════════════════════════════════════════════════════════════════════

class ConnectFourApp:
    def __init__(self, root):
        self.root = root
        self.root.title("CONNECT FOUR  ·  Minimax AI")
        self.root.configure(bg=BG)
        self.root.resizable(False, False)

        # Fonts
        self.fnt_title  = tkfont.Font(family="Courier New", size=22, weight="bold")
        self.fnt_sub    = tkfont.Font(family="Courier New", size=11)
        self.fnt_status = tkfont.Font(family="Courier New", size=13, weight="bold")
        self.fnt_btn    = tkfont.Font(family="Courier New", size=11, weight="bold")
        self.fnt_score  = tkfont.Font(family="Courier New", size=16, weight="bold")
        self.fnt_small  = tkfont.Font(family="Courier New", size=9)

        self.board = [[EMPTY]*COLS for _ in range(ROWS)]
        self.scores = {PLAYER: 0, AI: 0}
        self.game_over = False
        self.hover_col = -1
        self.ai_thinking = False
        self.win_cells = []
        self.pulse = 0
        self.drop_anims = []   # list of {piece, col, row, y_frac, done}
        self.player_turn = True   # player always has first turn

        self._build_ui()
        self._animate()

    # ── Layout ────────────────────────────────────────────────────────────────

    def _build_ui(self):
        # Title bar
        title_frame = tk.Frame(self.root, bg=BG)
        title_frame.pack(fill=tk.X, padx=24, pady=(18, 0))

        tk.Label(title_frame, text="CONNECT", font=self.fnt_title,
                 bg=BG, fg=P_COLOR).pack(side=tk.LEFT)
        tk.Label(title_frame, text=" FOUR", font=self.fnt_title,
                 bg=BG, fg=AI_COLOR).pack(side=tk.LEFT)
        tk.Label(title_frame, text="  ·  MINIMAX AI", font=self.fnt_sub,
                 bg=BG, fg=TEXT_DIM).pack(side=tk.LEFT, pady=6)

        # Score panel
        score_frame = tk.Frame(self.root, bg=PANEL_BG, bd=0, relief=tk.FLAT)
        score_frame.pack(fill=tk.X, padx=24, pady=(8, 0))

        # Player score
        pf = tk.Frame(score_frame, bg=PANEL_BG)
        pf.pack(side=tk.LEFT, expand=True, fill=tk.X, padx=16, pady=8)
        tk.Label(pf, text="● YOU", font=self.fnt_small, bg=PANEL_BG,
                 fg=P_GLOW).pack()
        self.lbl_p_score = tk.Label(pf, text="0", font=self.fnt_score,
                                    bg=PANEL_BG, fg=P_COLOR)
        self.lbl_p_score.pack()

        # VS
        tk.Label(score_frame, text="VS", font=self.fnt_sub,
                 bg=PANEL_BG, fg=TEXT_DIM).pack(side=tk.LEFT, expand=True)

        # AI score
        af = tk.Frame(score_frame, bg=PANEL_BG)
        af.pack(side=tk.RIGHT, expand=True, fill=tk.X, padx=16, pady=8)
        tk.Label(af, text="◆ AI", font=self.fnt_small, bg=PANEL_BG,
                 fg=AI_GLOW).pack()
        self.lbl_ai_score = tk.Label(af, text="0", font=self.fnt_score,
                                     bg=PANEL_BG, fg=AI_COLOR)
        self.lbl_ai_score.pack()

        # Main canvas (drop preview + board)
        total_h = DROP_H + BOARD_H + 8
        self.canvas = tk.Canvas(self.root, width=BOARD_W, height=total_h,
                                bg=BG, highlightthickness=0)
        self.canvas.pack(padx=24, pady=10)
        self.canvas.bind("<Motion>", self._on_mouse_move)
        self.canvas.bind("<Button-1>", self._on_click)
        self.canvas.bind("<Leave>", self._on_leave)

        # Status label
        self.status_var = tk.StringVar(value="Your turn — drop a disc!")
        self.lbl_status = tk.Label(self.root, textvariable=self.status_var,
                                   font=self.fnt_status, bg=BG, fg=TEXT_MAIN,
                                   pady=4)
        self.lbl_status.pack()

        # AI thinking indicator
        self.think_var = tk.StringVar(value="")
        tk.Label(self.root, textvariable=self.think_var, font=self.fnt_small,
                 bg=BG, fg=AI_COLOR).pack()

        # Buttons
        btn_frame = tk.Frame(self.root, bg=BG)
        btn_frame.pack(pady=(6, 18))

        self._make_btn(btn_frame, "⟳  NEW GAME", self._new_game).pack(
            side=tk.LEFT, padx=6)
        self._make_btn(btn_frame, "⚙  DEPTH  +", self._depth_up).pack(
            side=tk.LEFT, padx=6)
        self._make_btn(btn_frame, "  DEPTH  –", self._depth_down).pack(
            side=tk.LEFT, padx=6)

        self.depth_var = tk.StringVar(value=f"depth = {DEPTH}")
        tk.Label(self.root, textvariable=self.depth_var, font=self.fnt_small,
                 bg=BG, fg=TEXT_DIM).pack(pady=(0, 12))

        self._draw_board()

    def _make_btn(self, parent, text, cmd):
        btn = tk.Label(parent, text=text, font=self.fnt_btn,
                       bg=BTN_BG, fg=TEXT_MAIN, padx=14, pady=8,
                       cursor="hand2", relief=tk.FLAT)
        btn.bind("<Enter>", lambda e, b=btn: b.configure(bg=BTN_HOV, fg=AI_COLOR))
        btn.bind("<Leave>", lambda e, b=btn: b.configure(bg=BTN_BG, fg=TEXT_MAIN))
        btn.bind("<Button-1>", lambda e, c=cmd: c())
        return btn

    # ── Drawing ───────────────────────────────────────────────────────────────

    def _cell_xy(self, row, col):
        x = PAD + col * CELL_SIZE + CELL_SIZE // 2
        y = DROP_H + PAD + row * CELL_SIZE + CELL_SIZE // 2
        return x, y

    def _draw_board(self):
        c = self.canvas
        c.delete("all")

        # Board background rounded rect
        bx1, by1 = PAD//2, DROP_H + PAD//2
        bx2, by2 = BOARD_W - PAD//2, DROP_H + BOARD_H - PAD//2
        self._round_rect(c, bx1, by1, bx2, by2, 14, fill=GRID_BG, outline=GRID_LINE, width=2)

        # Grid cells
        for r in range(ROWS):
            for col in range(COLS):
                cx, cy = self._cell_xy(r, col)
                piece = self.board[r][col]

                is_win = (r, col) in self.win_cells
                if is_win:
                    # glow ring
                    glow_r = RADIUS + 6 + int(4 * math.sin(self.pulse * 0.2))
                    c.create_oval(cx - glow_r, cy - glow_r, cx + glow_r, cy + glow_r,
                                  fill="", outline=WIN_COLOR, width=3)

                if piece == EMPTY:
                    fill = CELL_EMPTY
                    outline = GRID_LINE
                elif piece == PLAYER:
                    fill = P_COLOR if not is_win else WIN_COLOR
                    outline = P_GLOW
                else:
                    fill = AI_COLOR if not is_win else WIN_COLOR
                    outline = AI_GLOW

                c.create_oval(cx - RADIUS, cy - RADIUS, cx + RADIUS, cy + RADIUS,
                              fill=fill, outline=outline, width=2 if piece != EMPTY else 1)

                if piece != EMPTY and not is_win:
                    # inner shine
                    sr = RADIUS // 3
                    c.create_oval(cx - RADIUS + 8, cy - RADIUS + 8,
                                  cx - RADIUS + 8 + sr, cy - RADIUS + 8 + sr,
                                  fill="white", outline="", stipple="gray50")

        # Drop animations (falling discs)
        for anim in self.drop_anims:
            if not anim["done"]:
                _, end_y = self._cell_xy(anim["row"], anim["col"])
                start_y = DROP_H // 2
                cy_ = int(start_y + (end_y - start_y) * anim["y_frac"])
                cx_ = PAD + anim["col"] * CELL_SIZE + CELL_SIZE // 2
                clr = P_COLOR if anim["piece"] == PLAYER else AI_COLOR
                gclr = P_GLOW if anim["piece"] == PLAYER else AI_GLOW
                c.create_oval(cx_ - RADIUS, cy_ - RADIUS, cx_ + RADIUS, cy_ + RADIUS,
                              fill=clr, outline=gclr, width=2)

        # Column hover arrow
        if (self.hover_col >= 0 and not self.game_over
                and self.player_turn and not self.ai_thinking):
            hx = PAD + self.hover_col * CELL_SIZE + CELL_SIZE // 2
            # hovering column highlight
            c.create_rectangle(
                                PAD + self.hover_col * CELL_SIZE + 4,
                                DROP_H + PAD//2,
                                PAD + (self.hover_col+1) * CELL_SIZE - 4,
                                DROP_H + BOARD_H - PAD//2,
                                fill="#2a2a2a",  # FIXED
                                outline=""
                            )
            # arrow
            hy = DROP_H // 2
            arrow_pts = [hx, hy + 14, hx - 12, hy - 8, hx + 12, hy - 8]
            c.create_polygon(arrow_pts, fill=P_COLOR, outline=P_GLOW, width=1)

        # Column labels
        for col in range(COLS):
            cx_ = PAD + col * CELL_SIZE + CELL_SIZE // 2
            c.create_text(cx_, DROP_H + BOARD_H - 6, text=str(col+1),
                          font=self.fnt_small, fill=TEXT_DIM)

    def _round_rect(self, canvas, x1, y1, x2, y2, r, **kwargs):
        points = [x1+r,y1, x2-r,y1, x2,y1, x2,y1+r,
                  x2,y2-r, x2,y2, x2-r,y2, x1+r,y2,
                  x1,y2, x1,y2-r, x1,y1+r, x1,y1]
        return canvas.create_polygon(points, smooth=True, **kwargs)

    # ── Animation loop ────────────────────────────────────────────────────────

    def _animate(self):
        self.pulse += 1
        updated = False

        for anim in self.drop_anims:
            if not anim["done"]:
                anim["y_frac"] = min(1.0, anim["y_frac"] + 0.09)
                if anim["y_frac"] >= 1.0:
                    anim["done"] = True
                    self.board[anim["row"]][anim["col"]] = anim["piece"]
                    self._post_drop(anim["piece"], anim["col"], anim["row"])
                updated = True

        if updated or self.win_cells:
            self._draw_board()

        self.root.after(30, self._animate)

    def _post_drop(self, piece, col, row):
        """Called after a disc finishes dropping."""
        if is_winning(self.board, piece):
            self.win_cells = get_winning_cells(self.board, piece)
            self.game_over = True
            if piece == PLAYER:
                self.scores[PLAYER] += 1
                self.lbl_p_score.config(text=str(self.scores[PLAYER]))
                self.status_var.set("🎉  YOU WIN!  Magnificent!")
                self.lbl_status.config(fg=P_COLOR)
            else:
                self.scores[AI] += 1
                self.lbl_ai_score.config(text=str(self.scores[AI]))
                self.status_var.set("🤖  AI WINS!  Better luck next time.")
                self.lbl_status.config(fg=AI_COLOR)
        elif not valid_cols(self.board):
            self.game_over = True
            self.status_var.set("⬛  DRAW!  Evenly matched.")
            self.lbl_status.config(fg=TEXT_DIM)
        else:
            # switch turns
            if piece == PLAYER:
                self.player_turn = False
                self._trigger_ai()
            else:
                self.player_turn = True
                self.ai_thinking = False
                self.think_var.set("")
                self.status_var.set("Your turn — drop a disc!")
                self.lbl_status.config(fg=TEXT_MAIN)

        self._draw_board()

    # ── Game logic ─────────────────────────────────────────────────────────────

    def _drop_disc(self, col, piece):
        """Start drop animation for piece in col."""
        if self.board[0][col] != EMPTY:
            return False
        # find landing row
        for r in range(ROWS - 1, -1, -1):
            if self.board[r][col] == EMPTY:
                self.drop_anims.append({
                    "piece": piece, "col": col, "row": r,
                    "y_frac": 0.0, "done": False
                })
                return True
        return False

    def _on_click(self, event):
        if self.game_over or not self.player_turn or self.ai_thinking:
            return
        # check any animation in progress
        if any(not a["done"] for a in self.drop_anims):
            return
        col = (event.x - PAD) // CELL_SIZE
        if 0 <= col < COLS:
            if self.board[0][col] != EMPTY:
                self.status_var.set("Column full! Choose another.")
                return
            self.player_turn = False
            self.status_var.set("AI is thinking…")
            self.lbl_status.config(fg=AI_COLOR)
            self._drop_disc(col, PLAYER)

    def _trigger_ai(self):
        self.ai_thinking = True
        self.think_var.set("◈ Minimax searching…")
        threading.Thread(target=self._ai_move, daemon=True).start()

    def _ai_move(self):
        global DEPTH
        t0 = time.time()
        col, _ = minimax(self.board, DEPTH, -math.inf, math.inf, True)
        elapsed = time.time() - t0
        # small delay so the "thinking" UI is visible
        delay = max(0.0, 0.4 - elapsed)
        time.sleep(delay)
        if col is None:
            vc = valid_cols(self.board)
            col = random.choice(vc) if vc else 0
        self.root.after(0, self._ai_place, col, elapsed)

    def _ai_place(self, col, elapsed):
        self.think_var.set(f"◈ evaluated in {elapsed:.2f}s  (depth={DEPTH})")
        self._drop_disc(col, AI)
        self._draw_board()

    def _on_mouse_move(self, event):
        col = (event.x - PAD) // CELL_SIZE
        if 0 <= col < COLS and not self.game_over and self.player_turn:
            if col != self.hover_col:
                self.hover_col = col
                self._draw_board()
        else:
            if self.hover_col != -1:
                self.hover_col = -1
                self._draw_board()

    def _on_leave(self, event):
        self.hover_col = -1
        self._draw_board()

    # ── Controls ──────────────────────────────────────────────────────────────

    def _new_game(self):
        global DEPTH
        self.board = [[EMPTY]*COLS for _ in range(ROWS)]
        self.game_over = False
        self.hover_col = -1
        self.ai_thinking = False
        self.win_cells = []
        self.drop_anims = []
        self.player_turn = True
        self.status_var.set("Your turn — drop a disc!")
        self.lbl_status.config(fg=TEXT_MAIN)
        self.think_var.set("")
        self._draw_board()

    def _depth_up(self):
        global DEPTH
        if DEPTH < 8:
            DEPTH += 1
            self.depth_var.set(f"depth = {DEPTH}")

    def _depth_down(self):
        global DEPTH
        if DEPTH > 2:
            DEPTH -= 1
            self.depth_var.set(f"depth = {DEPTH}")


# ══════════════════════════════════════════════════════════════════════════════
if __name__ == "__main__":
    root = tk.Tk()
    app = ConnectFourApp(root)
    root.mainloop()