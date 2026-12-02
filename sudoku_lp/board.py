"""Board geometry for n × n Sudoku (n a perfect square: 4, 9, 16, 25).

Everything the pipeline needs to know about the board size lives here: units, peers, the row
layout of the base matrix, candidate labels, symbols and a bit-mask completion counter. The 9 × 9
board reproduces the module-level constants of lp_experiment_9x9 exactly (same unit order, same
matrix rows, same labels), so passing ``board=BOARD9`` changes nothing for existing results.
"""

from functools import partial
from itertools import product
from math import isqrt

from sudoku_lp.lp_experiment_9x9 import build_matrix
from sudoku_lp.lp_experiment_rules_9x9 import overlapping_units

SYMBOLS = "123456789ABCDEFGHIJKLMNOP"


class Board:
    def __init__(self, size):
        box = isqrt(size)
        if box * box != size or not 4 <= size <= len(SYMBOLS):
            raise ValueError(f"Unsupported board size {size}")
        self.size, self.box = size, box
        self.symbols = SYMBOLS[:size]
        self.digits = range(size)
        self.cells = range(size * size)
        rows = [tuple(size * row + col for col in self.digits) for row in self.digits]
        cols = list(zip(*rows))
        boxes = [tuple((row + dr) * size + col + dc for dr, dc in product(range(box), repeat=2))
                 for row, col in product(range(0, size, box), repeat=2)]
        self.rows, self.cols, self.boxes = rows, cols, boxes
        self.units = rows + cols + boxes
        self.cell_units = [tuple(i for i, unit in enumerate(self.units) if cell in unit) for cell in self.cells]
        self.peers = [set().union(*(self.units[i] for i in indices)) - {cell}
                      for cell, indices in enumerate(self.cell_units)]
        self.overlaps = overlapping_units(boxes, rows + cols)
        self.build_matrix = partial(build_matrix, size=size, cell_units=self.cell_units)
        self.full = (1 << size) - 1

    def label(self, cell, digit):
        row, col = divmod(cell, self.size)
        return f"r{row + 1}c{col + 1}={self.symbols[digit]}"

    def decode(self, text):
        """Givens string -> tuple of digits (-1 for an empty cell, written '.' or '0')."""
        cleaned = "".join(text.split())
        if len(cleaned) != self.size ** 2:
            raise ValueError(f"Expected {self.size ** 2} cells, got {len(cleaned)}")
        return tuple(-1 if symbol in ".0" else self.symbols.index(symbol) for symbol in cleaned)

    def encode(self, digits):
        return "".join("." if digit < 0 else self.symbols[digit] for digit in digits)

    def completions(self, givens, limit):
        """Up to ``limit`` completions by bit-mask backtracking (most constrained cell first)."""
        board = list(givens)
        used = [0] * len(self.units)
        blanks = [cell for cell in self.cells if board[cell] < 0]
        for cell in self.cells:
            if board[cell] < 0:
                continue
            bit = 1 << board[cell]
            for unit in self.cell_units[cell]:
                if used[unit] & bit:
                    return []
                used[unit] |= bit
        found = []

        def search():
            if not blanks:
                found.append(tuple(board))
                return
            best_count = self.size + 1
            for index, cell in enumerate(blanks):
                row, col, box = self.cell_units[cell]
                options = self.full & ~(used[row] | used[col] | used[box])
                count = options.bit_count()
                if count == 0:
                    return
                if count < best_count:
                    best_index, best_options, best_count = index, options, count
            blanks[best_index], blanks[-1] = blanks[-1], blanks[best_index]
            cell = blanks.pop()
            for digit in self.digits:
                if not best_options & (1 << digit):
                    continue
                board[cell] = digit
                bit = 1 << digit
                for unit in self.cell_units[cell]:
                    used[unit] |= bit
                search()
                for unit in self.cell_units[cell]:
                    used[unit] ^= bit
                if len(found) == limit:
                    break
            board[cell] = -1
            blanks.append(cell)
            blanks[best_index], blanks[-1] = blanks[-1], blanks[best_index]

        search()
        return found


BOARD9 = Board(9)


def board_for_givens(text):
    """The board whose cell count matches a givens string (81 -> 9 × 9, 256 -> 16 × 16, ...)."""
    cells = len("".join(text.split()))
    size = isqrt(cells)
    if size * size != cells:
        raise ValueError(f"{cells} cells is not a square board")
    return BOARD9 if size == 9 else Board(size)
