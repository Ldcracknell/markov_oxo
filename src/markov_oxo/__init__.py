import random

EMPTY_BOARD = " " * 9

WIN_LINES = [
    (0, 1, 2), (3, 4, 5), (6, 7, 8),  # rows
    (0, 3, 6), (1, 4, 7), (2, 5, 8),  # columns
    (0, 4, 8), (2, 4, 6),             # diagonals
]

def format_board(board: str) -> str:
    rows = [f" {board[i]} | {board[i + 1]} | {board[i + 2]} " for i in (0, 3, 6)]
    return "\n-----------\n".join(rows)

def turn(board: str) -> str:
    if board.count('X') == board.count('O'):
        return 'X'
    else:
        return 'O'

def legal_moves(board: str) -> list[int]:
    empty = []
    for i in range(9):
        if board[i] == " ":
            empty.append(i)

    return empty

def apply_move(board: str, index: int, player: str) -> str:
    return board[:index] + player + board[index + 1:]

def winner(board: str) -> str | None:
    for a, b, c in WIN_LINES:
        if board[a] != " ":
            if board[a] == board[b] == board[c]:
                return board[a]
    return None

def is_game_over(board: str) -> bool:
    if winner(board) != None:
        return True

    for i in range(9):
        if board[i] == " ":
            return False

    return True

#clockwise
ROTATE_90 = (6, 3, 0, 7, 4, 1, 8, 5, 2)
FLIP_H = (2, 1, 0, 5, 4, 3, 8, 7, 6)


def transform(board: str, perm: tuple[int, ...]) -> str:
    result = ""

    for i in range(9):
        result += board[perm[i]]

    return result

def canonical(board: str) -> str:
    variants = []

    for i in range(4):
        variants.append(board)
        variants.append(transform(board, FLIP_H))
        board = transform(board, ROTATE_90)

    return min(variants)

def build_graph() -> dict[str, dict[str, float]]:
    graph = {}
    to_visit = [EMPTY_BOARD]

    while to_visit:
        state = to_visit.pop()
        if state not in graph:
            if is_game_over(state):
                graph[state] = {}
            else:
                probs = {}
                for i in legal_moves(state):
                    next = canonical(apply_move(state, i, turn(state)))
                    if next in probs:
                        probs[next] = probs[next] + 1 / len(legal_moves(state))
                    else:
                        probs[next]  = 0 + 1 / len(legal_moves(state))

                    if next not in graph:
                        to_visit.append(next)
                graph[state] = probs
                
    return graph

def reward(board: str, bot: str) -> int:
    if winner(board) == bot:    
        return 1
    elif winner(board) != None:
        return -1
    else:
        return 0


def solve_mrp(
    graph: dict[str, dict[str, float]],
    gamma: float = 0.9,
    bot: str = "O",
) -> dict[str, float]:
    V = {}
    states = sorted(graph, key=lambda s: s.count(" "))

    for s in states:
        if is_game_over(s):
            V[s] = reward(s, bot)
        else:
            total = 0
            for next, prob in graph[s].items():
                total += prob * V[next]
            V[s] = gamma * total

    return V

def solve_mdp(
    graph: dict[str, dict[str, float]],
    gamma: float = 0.9,
    bot: str = "O",
) -> dict[str, float]:
    V = {}
    states = sorted(graph, key=lambda s: s.count(" "))

    for s in states:
        if is_game_over(s):
            V[s] = reward(s, bot)
        elif turn(s) == bot:
            scores = []
            for next in graph[s]:
                scores.append(V[next])
            V[s] = gamma * max(scores)
        else:
            scores = []
            for next in graph[s]:
                scores.append(V[next])
            V[s] = gamma * min(scores)

    return V

def best_move(board: str, V: dict[str, float], bot: str = "O") -> int:
    best_score = -2
    best_move = -1
    for move in legal_moves(board):
        score = V[canonical(apply_move(board, move, bot))]
        if score > best_score:
            best_score = score
            best_move = move

    return best_move

def play(V: dict[str, float], bot: str = "O") -> None:
    board = EMPTY_BOARD
    while not is_game_over(board):
        if turn(board) == bot:
            board = apply_move(board, best_move(board, V, bot), turn(board))
        else:
            print(format_board(board))
            move = -1
            while move not in legal_moves(board):
                move = int(input("Your move (1-9): ")) - 1
            board = apply_move(board, move, turn(board))

    print(format_board(board))
    w = winner(board)
    if w is None:
        print("Draw!")
    else:
        print(f"{w} wins!")

def main() -> None:
    graph = build_graph()
    bot = random.choice(["X", "O"])
    player = "O" if bot == "X" else "X"
    V = solve_mdp(graph, 0.99, bot)
    print("You are " + player)
    play(V, bot)

if __name__ == "__main__":
    main()
