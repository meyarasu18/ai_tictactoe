"""
AI Game Decision System — Tic-Tac-Toe
======================================
Algorithms: Minimax + Alpha-Beta Pruning
Difficulty: Easy | Medium | Hard
Features:
  - Human vs AI gameplay (CLI)
  - 3 difficulty levels
  - AI decision log with scores & nodes explored
  - Game analytics (wins/losses/draws, avg nodes, timing)
  - Hint system
"""

import random
import time
import math

# ─────────────────────────────────────────
#  CONSTANTS
# ─────────────────────────────────────────
WIN_LINES = [
    [0, 1, 2], [3, 4, 5], [6, 7, 8],   # rows
    [0, 3, 6], [1, 4, 7], [2, 5, 8],   # cols
    [0, 4, 8], [2, 4, 6],               # diagonals
]

DIFFICULTY_DEPTH = {"easy": 1, "medium": 3, "hard": 9}

# ─────────────────────────────────────────
#  DISPLAY
# ─────────────────────────────────────────
def print_board(board):
    symbols = {None: "·", "X": "X", "O": "O"}
    print()
    for row in range(3):
        cells = []
        for col in range(3):
            idx = row * 3 + col
            cells.append(f" {symbols[board[idx]]} ")
        print("│".join(cells))
        if row < 2:
            print("───┼───┼───")
    print()

def print_board_with_indices():
    print("\n  Position reference:")
    for row in range(3):
        cells = [f" {row*3+col+1} " for col in range(3)]
        print("│".join(cells))
        if row < 2:
            print("───┼───┼───")
    print()

def print_header():
    print("=" * 50)
    print("   AI GAME DECISION SYSTEM — TIC-TAC-TOE")
    print("   Minimax + Alpha-Beta Pruning")
    print("=" * 50)

def print_scores(analytics):
    w, d, l = analytics["wins"], analytics["draws"], analytics["losses"]
    total = w + d + l
    rate = f"{w/total*100:.0f}%" if total > 0 else "—"
    print(f"\n  Scoreboard │ W:{w}  D:{d}  L:{l}  │ Win rate: {rate}")
    if analytics["move_times"]:
        avg_nodes = analytics["total_nodes"] // max(analytics["ai_moves"], 1)
        avg_ms = sum(analytics["move_times"]) / len(analytics["move_times"])
        print(f"  Analytics  │ AI moves: {analytics['ai_moves']}  │ Avg nodes: {avg_nodes}  │ Avg time: {avg_ms:.1f}ms")

# ─────────────────────────────────────────
#  GAME LOGIC
# ─────────────────────────────────────────
def check_winner(board):
    for line in WIN_LINES:
        a, b, c = line
        if board[a] and board[a] == board[b] == board[c]:
            return board[a]
    if all(cell is not None for cell in board):
        return "draw"
    return None

def get_empty(board):
    return [i for i, v in enumerate(board) if v is None]

# ─────────────────────────────────────────
#  HEURISTIC SCORE (for limited depth)
# ─────────────────────────────────────────
def heuristic_score(board, ai_sym, player_sym):
    score = 0
    for line in WIN_LINES:
        ai_count = sum(1 for i in line if board[i] == ai_sym)
        pl_count = sum(1 for i in line if board[i] == player_sym)
        if ai_count > 0 and pl_count == 0:
            score += 3 if ai_count == 2 else 1
        if pl_count > 0 and ai_count == 0:
            score -= 3 if pl_count == 2 else 1
    if board[4] == ai_sym:
        score += 2
    elif board[4] == player_sym:
        score -= 2
    return score

# ─────────────────────────────────────────
#  MINIMAX + ALPHA-BETA PRUNING
# ─────────────────────────────────────────
nodes_explored = 0

def minimax(board, depth, is_max, alpha, beta, max_depth, ai_sym, player_sym):
    global nodes_explored
    nodes_explored += 1

    winner = check_winner(board)
    if winner == ai_sym:
        return 10 - depth
    if winner == player_sym:
        return depth - 10
    if winner == "draw":
        return 0
    if depth >= max_depth:
        return heuristic_score(board, ai_sym, player_sym)

    moves = get_empty(board)

    if is_max:
        best = -math.inf
        for m in moves:
            board[m] = ai_sym
            val = minimax(board, depth + 1, False, alpha, beta, max_depth, ai_sym, player_sym)
            board[m] = None
            best = max(best, val)
            alpha = max(alpha, best)
            if beta <= alpha:
                break
        return best
    else:
        best = math.inf
        for m in moves:
            board[m] = player_sym
            val = minimax(board, depth + 1, True, alpha, beta, max_depth, ai_sym, player_sym)
            board[m] = None
            best = min(best, val)
            beta = min(beta, best)
            if beta <= alpha:
                break
        return best

# ─────────────────────────────────────────
#  AI MOVE SELECTION
# ─────────────────────────────────────────
def get_ai_move(board, difficulty, ai_sym, player_sym):
    global nodes_explored
    nodes_explored = 0
    moves = get_empty(board)
    max_depth = DIFFICULTY_DEPTH[difficulty]

    # Easy: mostly random
    if difficulty == "easy" and random.random() < 0.6:
        move = random.choice(moves)
        return move, [{
            "move": move, "score": 0,
            "nodes": nodes_explored, "note": "random"
        }]

    scores = []
    best_score = -math.inf
    best_move = moves[0]

    for m in moves:
        board[m] = ai_sym
        score = minimax(board, 0, False, -math.inf, math.inf, max_depth, ai_sym, player_sym)
        board[m] = None
        scores.append({"move": m, "score": score})
        if score > best_score:
            best_score = score
            best_move = m

    # Medium: occasional suboptimal play
    if difficulty == "medium":
        top_moves = [s for s in scores if s["score"] >= best_score - 2]
        chosen = random.choice(top_moves)
        best_move = chosen["move"]

    return best_move, scores

# ─────────────────────────────────────────
#  HINT SYSTEM
# ─────────────────────────────────────────
def get_hint(board, player_sym, ai_sym):
    moves = get_empty(board)
    best_score = -math.inf
    best_move = moves[0]
    for m in moves:
        board[m] = player_sym
        winner = check_winner(board)
        score = 100 if winner == player_sym else -heuristic_score(board, ai_sym, player_sym)
        board[m] = None
        if score > best_score:
            best_score = score
            best_move = m
    return best_move

# ─────────────────────────────────────────
#  PRINT AI DECISION LOG
# ─────────────────────────────────────────
def print_decision_log(move, scores, nodes, elapsed_ms, difficulty):
    print(f"\n  ┌─ AI Decision Log ({'Minimax' if difficulty != 'easy' else 'Random/Minimax'})")
    sorted_scores = sorted(scores, key=lambda s: s["score"], reverse=True)
    for s in sorted_scores:
        marker = " ← CHOSEN" if s["move"] == move else ""
        bar_val = max(-10, min(10, s["score"]))
        bar_len = int((bar_val + 10) / 20 * 10)
        bar = " " * bar_len + " " * (10 - bar_len)
        print(f"  │ Pos {s['move']+1}: score={s['score']:+3d}  [{bar}]{marker}")
    print(f"  └─ Nodes explored: {nodes:,}  │  Time: {elapsed_ms:.1f}ms  │  Depth: {DIFFICULTY_DEPTH[difficulty]}")

# ─────────────────────────────────────────
#  GAME LOOP
# ─────────────────────────────────────────
def choose_difficulty():
    levels = {"1": "easy", "2": "medium", "3": "hard"}
    descriptions = {
        "easy":   "Random moves + shallow minimax. Good for beginners.",
        "medium": "Heuristic + depth-3 minimax. Makes some mistakes.",
        "hard":   "Full minimax + alpha-beta. Perfect play. Unbeatable.",
    }
    print("\n  Select difficulty:")
    print("  [1] Easy   —", descriptions["easy"])
    print("  [2] Medium —", descriptions["medium"])
    print("  [3] Hard   —", descriptions["hard"])
    while True:
        choice = input("  Your choice (1/2/3): ").strip()
        if choice in levels:
            d = levels[choice]
            print(f"\n  ✓ Difficulty set to: {d.upper()}")
            print(f"  {descriptions[d]}")
            return d
        print("  Invalid choice. Enter 1, 2, or 3.")

def choose_symbol():
    print("\n  Choose your symbol:")
    print("  [1] X  (you go first)")
    print("  [2] O  (AI goes first)")
    while True:
        choice = input("  Your choice (1/2): ").strip()
        if choice == "1":
            return "X", "O"
        elif choice == "2":
            return "O", "X"
        print("  Invalid. Enter 1 or 2.")

def player_input(board, player_sym):
    moves = get_empty(board)
    while True:
        raw = input(f"  Your move (1-9) or 'h' for hint: ").strip().lower()
        if raw == "h":
            return "hint"
        try:
            idx = int(raw) - 1
            if 0 <= idx <= 8 and idx in moves:
                return idx
            elif 0 <= idx <= 8:
                print("  That cell is already taken.")
            else:
                print("  Enter a number 1–9.")
        except ValueError:
            print("  Invalid input.")

def play_game(difficulty, analytics):
    board = [None] * 9
    player_sym, ai_sym = choose_symbol()
    current = "X"  # X always goes first

    print_board_with_indices()
    print(f"  You are: {player_sym}  │  AI is: {ai_sym}")
    print_board(board)

    while True:
        winner = check_winner(board)
        if winner:
            break

        if current == player_sym:
            action = player_input(board, player_sym)
            if action == "hint":
                hint = get_hint(board, player_sym, ai_sym)
                print(f"\n  💡 Hint: Position {hint + 1} is your best move.")
                continue
            board[action] = player_sym
            print(f"\n  You placed {player_sym} at position {action + 1}")
        else:
            print(f"\n  AI ({ai_sym}) is thinking...")
            t0 = time.perf_counter()
            move, scores = get_ai_move(board, difficulty, ai_sym, player_sym)
            elapsed = (time.perf_counter() - t0) * 1000

            board[move] = ai_sym
            analytics["ai_moves"] += 1
            analytics["total_nodes"] += nodes_explored
            analytics["move_times"].append(elapsed)

            print_decision_log(move, scores, nodes_explored, elapsed, difficulty)
            print(f"\n  AI placed {ai_sym} at position {move + 1}")

        print_board(board)
        current = "O" if current == "X" else "X"

    winner = check_winner(board)
    analytics["games"] += 1
    if winner == player_sym:
        analytics["wins"] += 1
        print("   YOU WIN!")
    elif winner == "draw":
        analytics["draws"] += 1
        print("   It's a DRAW!")
    else:
        analytics["losses"] += 1
        print("   AI WINS!")

    print_scores(analytics)

def main():
    print_header()
    difficulty = choose_difficulty()
    analytics = {
        "wins": 0, "losses": 0, "draws": 0, "games": 0,
        "ai_moves": 0, "total_nodes": 0, "move_times": []
    }

    while True:
        play_game(difficulty, analytics)
        again = input("\n  Play again? (y/n) or 'd' to change difficulty: ").strip().lower()
        if again == "d":
            difficulty = choose_difficulty()
        elif again != "y":
            print("\n  Thanks for playing! Final stats:")
            print_scores(analytics)
            break

if __name__ == "__main__":
    main()
