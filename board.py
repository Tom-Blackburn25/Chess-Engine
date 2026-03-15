class Board:
    def __init__(self):
        self.board = [[{'piece': None, 'color': None, 'has_moved': False} for _ in range(8)] for _ in range(8)]
        self.castling_rights = {'white_kingside': True, 'white_queenside': True, 'black_kingside': True, 'black_queenside': True}
        self.en_passant_target = None
        self.setup_initial_position()

    def setup_initial_position(self):
        # Black pieces (rank 8, row 0)
        self.board[0][0] = {'piece': 'rook', 'color': 'black', 'has_moved': False}
        self.board[0][1] = {'piece': 'knight', 'color': 'black', 'has_moved': False}
        self.board[0][2] = {'piece': 'bishop', 'color': 'black', 'has_moved': False}
        self.board[0][3] = {'piece': 'queen', 'color': 'black', 'has_moved': False}
        self.board[0][4] = {'piece': 'king', 'color': 'black', 'has_moved': False}
        self.board[0][5] = {'piece': 'bishop', 'color': 'black', 'has_moved': False}
        self.board[0][6] = {'piece': 'knight', 'color': 'black', 'has_moved': False}
        self.board[0][7] = {'piece': 'rook', 'color': 'black', 'has_moved': False}

        # Black pawns (rank 7, row 1)
        for i in range(8):
            self.board[1][i] = {'piece': 'pawn', 'color': 'black', 'has_moved': False}

        # White pawns (rank 2, row 6)
        for i in range(8):
            self.board[6][i] = {'piece': 'pawn', 'color': 'white', 'has_moved': False}

        # White pieces (rank 1, row 7)
        self.board[7][0] = {'piece': 'rook', 'color': 'white', 'has_moved': False}
        self.board[7][1] = {'piece': 'knight', 'color': 'white', 'has_moved': False}
        self.board[7][2] = {'piece': 'bishop', 'color': 'white', 'has_moved': False}
        self.board[7][3] = {'piece': 'queen', 'color': 'white', 'has_moved': False}
        self.board[7][4] = {'piece': 'king', 'color': 'white', 'has_moved': False}
        self.board[7][5] = {'piece': 'bishop', 'color': 'white', 'has_moved': False}
        self.board[7][6] = {'piece': 'knight', 'color': 'white', 'has_moved': False}
        self.board[7][7] = {'piece': 'rook', 'color': 'white', 'has_moved': False}

    def get_piece(self, row, col):
        if 0 <= row < 8 and 0 <= col < 8:
            return self.board[row][col]
        else:
            return {'piece': None, 'color': None, 'has_moved': False}

    def set_piece(self, row, col, piece_dict):
        self.board[row][col] = piece_dict

    def move_piece(self, from_row, from_col, to_row, to_col):
        piece = self.board[from_row][from_col]
        self.board[to_row][to_col] = piece
        self.board[from_row][from_col] = {'piece': None, 'color': None, 'has_moved': False}
        if piece['piece'] is not None:
            piece['has_moved'] = True
            if piece['piece'] == 'pawn':
                if abs(from_row - to_row) == 2:
                    self.en_passant_target = ((from_row + to_row) // 2, to_col)
                else:
                    self.en_passant_target = None
                if to_row == 0 or to_row == 7:
                    piece['piece'] = 'queen'  # promote to queen
                # en passant capture
                if self.en_passant_target == (to_row, to_col):
                    captured_row = from_row
                    self.board[captured_row][to_col] = {'piece': None, 'color': None, 'has_moved': False}
            else:
                self.en_passant_target = None
            # castling
            if piece['piece'] == 'king' and abs(from_col - to_col) == 2:
                if to_col > from_col:  # kingside
                    rook = self.board[to_row][7]
                    self.board[to_row][5] = rook
                    self.board[to_row][7] = {'piece': None, 'color': None, 'has_moved': False}
                    rook['has_moved'] = True
                else:  # queenside
                    rook = self.board[to_row][0]
                    self.board[to_row][3] = rook
                    self.board[to_row][0] = {'piece': None, 'color': None, 'has_moved': False}
                    rook['has_moved'] = True

    def is_empty(self, row, col):
        return self.board[row][col]['piece'] is None

    def is_enemy(self, row, col, color):
        piece = self.board[row][col]
        return piece['piece'] is not None and piece['color'] != color

    def is_ally(self, row, col, color):
        piece = self.board[row][col]
        return piece['piece'] is not None and piece['color'] == color

    def is_attacked(self, row, col, by_color):
        for r in range(8):
            for c in range(8):
                piece = self.board[r][c]
                if piece['color'] == by_color:
                    if (row, col) in self.get_possible_moves(r, c):
                        return True
        return False

    def is_in_check(self, color):
        king_pos = None
        for r in range(8):
            for c in range(8):
                piece = self.board[r][c]
                if piece['piece'] == 'king' and piece['color'] == color:
                    king_pos = (r, c)
                    break
        if not king_pos:
            return False
        enemy_color = 'black' if color == 'white' else 'white'
        return self.is_attacked(king_pos[0], king_pos[1], enemy_color)

    def get_possible_moves(self, row, col):
        from moves import get_possible_moves
        return get_possible_moves(self, row, col)

    def get_legal_moves(self, row, col):
        piece = self.board[row][col]
        if piece['piece'] is None:
            return []
        color = piece['color']
        possible = self.get_possible_moves(row, col)
        legal = []
        for move in possible:
            to_row, to_col = move
            saved_to = self.board[to_row][to_col].copy()
            saved_from = self.board[row][col].copy()
            saved_rights = self.castling_rights.copy()
            saved_ep = self.en_passant_target
            is_ep = piece['piece'] == 'pawn' and self.en_passant_target == (to_row, to_col)
            if is_ep:
                captured_row = row
                captured_col = to_col
                saved_captured = self.board[captured_row][captured_col].copy()
            else:
                saved_captured = None
            self.move_piece(row, col, to_row, to_col)
            if not self.is_in_check(color):
                legal.append(move)
            # undo
            self.board[row][col] = saved_from
            self.board[to_row][to_col] = saved_to
            self.castling_rights = saved_rights
            self.en_passant_target = saved_ep
            if is_ep:
                self.board[captured_row][captured_col] = saved_captured
        return legal

    def print_board(self):
        for row in range(8):
            line = ''
            for col in range(8):
                piece = self.board[row][col]
                if piece['piece'] is None:
                    line += '. '
                else:
                    symbol = piece['piece'][0].upper() if piece['color'] == 'white' else piece['piece'][0].lower()
                    line += symbol + ' '
            print(line)
        print()