"""Sudoku 9x9 dưới dạng CSP. Không phụ thuộc vào giao diện hay thư viện ngoài."""
from collections import deque
from dataclasses import dataclass
from time import perf_counter

BACKTRACKING = "Backtracking"
AC3 = "Backtracking + AC-3"
MRV = "Backtracking + AC-3 + MRV"
METHODS = (BACKTRACKING, AC3, MRV)
DIGITS = set(range(1, 10))
CELLS = [(r, c) for r in range(9) for c in range(9)]

# X: 81 biến (r, c). C: hai ô cùng hàng, cột hoặc khối 3x3 phải khác nhau.
PEERS = {}
for r, c in CELLS:
    box_r, box_c = 3 * (r // 3), 3 * (c // 3)
    neighbors = ({(r, j) for j in range(9)} |
                 {(i, c) for i in range(9)} |
                 {(i, j) for i in range(box_r, box_r + 3)
                  for j in range(box_c, box_c + 3)})
    PEERS[r, c] = tuple(sorted(neighbors - {(r, c)}))


@dataclass
class SolveResult:
    solution: list | None
    elapsed_ms: float = 0.0
    nodes: int = 0          # Số lần gọi hàm tìm kiếm
    attempts: int = 0       # Số quyết định thử gán giá trị
    backtracks: int = 0     # Số quyết định thử nhưng không dẫn tới lời giải
    reductions: int = 0     # Số giá trị AC-3 loại bỏ (kể cả nhánh thất bại)


def validate_board(board):
    """Kiểm tra kích thước, miền giá trị và các số đã cho. 0 là ô trống."""
    if len(board) != 9 or any(len(row) != 9 for row in board):
        raise ValueError("Bảng Sudoku phải có kích thước 9×9.")
    if any(type(v) is not int or not 0 <= v <= 9 for row in board for v in row):
        raise ValueError("Chỉ chấp nhận các số nguyên từ 0 đến 9.")
    for r, c in CELLS:
        v = board[r][c]
        if v and any(board[i][j] == v for i, j in PEERS[r, c]):
            raise ValueError(f"Trùng số {v} tại hàng {r+1}, cột {c+1} "
                             "(cùng hàng, cột hoặc khối 3×3).")


def backtracking(board, stats):
    """Phiên bản 1: chọn ô trống đầu tiên, thử giá trị hợp lệ, quay lui."""
    stats.nodes += 1
    cell = next(((r, c) for r, c in CELLS if board[r][c] == 0), None)
    if cell is None:
        return [row[:] for row in board]
    r, c = cell
    forbidden = {board[i][j] for i, j in PEERS[cell]}
    for value in sorted(DIGITS - forbidden):
        stats.attempts += 1
        board[r][c] = value
        solution = backtracking(board, stats)
        if solution is not None:
            return solution
        board[r][c] = 0
        stats.backtracks += 1
    return None


def revise(domains, xi, xj, stats):
    """Xóa giá trị của Xi nếu không có giá trị nào của Xj thỏa Xi != Xj."""
    unsupported = {a for a in domains[xi]
                   if not any(a != b for b in domains[xj])}
    if not unsupported:
        return False
    domains[xi].difference_update(unsupported)
    stats.reductions += len(unsupported)
    return True


def ac3(domains, stats, arcs=None):
    """Lan truyền ràng buộc đến khi ổn định hoặc phát hiện miền rỗng."""
    queue = deque(arcs if arcs is not None else
                  ((xi, xj) for xi in CELLS for xj in PEERS[xi]))
    while queue:
        xi, xj = queue.popleft()
        if revise(domains, xi, xj, stats):
            if not domains[xi]:
                return False
            # Xi thay đổi: các ô liên quan phải được kiểm tra lại.
            queue.extend((xk, xi) for xk in PEERS[xi] if xk != xj)
    return True


def search_csp(domains, stats, use_mrv=False):
    """Phiên bản 2/3: Backtracking, duy trì AC-3 sau mỗi lần gán; MRV tùy chọn."""
    stats.nodes += 1
    unassigned = [cell for cell in CELLS if len(domains[cell]) > 1]
    if not unassigned:
        return [[next(iter(domains[r, c])) for c in range(9)] for r in range(9)]

    # MRV ưu tiên ô có miền nhỏ nhất; nếu bằng nhau chọn theo thứ tự hàng/cột.
    cell = min(unassigned, key=lambda x: len(domains[x])) if use_mrv else unassigned[0]
    for value in sorted(domains[cell]):
        stats.attempts += 1
        # Sao chép miền để không làm thay đổi trạng thái của nhánh trước.
        new_domains = {key: values.copy() for key, values in domains.items()}
        new_domains[cell] = {value}
        # Chỉ cần bắt đầu kiểm tra các cung hướng về ô vừa được gán.
        arcs = [(neighbor, cell) for neighbor in PEERS[cell]]
        if ac3(new_domains, stats, arcs):
            solution = search_csp(new_domains, stats, use_mrv)
            if solution is not None:
                return solution
        stats.backtracks += 1
    return None


def solve(board, method=MRV):
    """Hàm chính để ứng dụng gọi. Không sửa bảng đầu vào; trả về SolveResult."""
    if method not in METHODS:
        raise ValueError("Phương pháp giải không hợp lệ.")
    validate_board(board)
    stats = SolveResult(solution=None)
    start = perf_counter()
    if method == BACKTRACKING:
        stats.solution = backtracking([list(row) for row in board], stats)
    else:
        # D: ô cho trước có miền 1 giá trị; ô trống có miền {1,...,9}.
        domains = {cell: ({board[cell[0]][cell[1]]} if board[cell[0]][cell[1]]
                          else DIGITS.copy()) for cell in CELLS}
        if ac3(domains, stats):
            stats.solution = search_csp(domains, stats, use_mrv=(method == MRV))
    stats.elapsed_ms = (perf_counter() - start) * 1000
    return stats
