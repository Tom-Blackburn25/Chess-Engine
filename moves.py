def get_possible_moves(board, row, col):
    piece = board.get_piece(row, col)
    if piece['piece'] is None:
        return []
    color = piece['color']
    enemy_color = 'black' if color == 'white' else 'white'
    moves = []
    if piece['piece'] == 'pawn':
        direction = -1 if color == 'white' else 1
        # move forward
        if 0 <= row + direction < 8 and board.is_empty(row + direction, col):
            moves.append((row + direction, col))
            if not piece['has_moved'] and 0 <= row + 2*direction < 8 and board.is_empty(row + 2*direction, col):
                moves.append((row + 2*direction, col))
        # capture diagonal
        for dc in [-1, 1]:
            if 0 <= col + dc < 8 and 0 <= row + direction < 8 and board.is_enemy(row + direction, col + dc, color):
                moves.append((row + direction, col + dc))
        # en passant
        if board.en_passant_target:
            et_row, et_col = board.en_passant_target
            if et_row == row + direction and abs(et_col - col) == 1:
                moves.append((et_row, et_col))
    elif piece['piece'] == 'rook':
        directions = [(-1, 0), (1, 0), (0, -1), (0, 1)]
        for dr, dc in directions:
            r, c = row + dr, col + dc
            while 0 <= r < 8 and 0 <= c < 8:
                if board.is_empty(r, c):
                    moves.append((r, c))
                elif board.is_enemy(r, c, color):
                    moves.append((r, c))
                    break
                else:
                    break
                r += dr
                c += dc
    elif piece['piece'] == 'bishop':
        directions = [(-1, -1), (-1, 1), (1, -1), (1, 1)]
        for dr, dc in directions:
            r, c = row + dr, col + dc
            while 0 <= r < 8 and 0 <= c < 8:
                if board.is_empty(r, c):
                    moves.append((r, c))
                elif board.is_enemy(r, c, color):
                    moves.append((r, c))
                    break
                else:
                    break
                r += dr
                c += dc
    elif piece['piece'] == 'queen':
        directions = [(-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (-1, 1), (1, -1), (1, 1)]
        for dr, dc in directions:
            r, c = row + dr, col + dc
            while 0 <= r < 8 and 0 <= c < 8:
                if board.is_empty(r, c):
                    moves.append((r, c))
                elif board.is_enemy(r, c, color):
                    moves.append((r, c))
                    break
                else:
                    break
                r += dr
                c += dc
    elif piece['piece'] == 'knight':
        knight_moves = [(-2, -1), (-2, 1), (-1, -2), (-1, 2), (1, -2), (1, 2), (2, -1), (2, 1)]
        for dr, dc in knight_moves:
            r, c = row + dr, col + dc
            if 0 <= r < 8 and 0 <= c < 8 and not board.is_ally(r, c, color):
                moves.append((r, c))
    elif piece['piece'] == 'king':
        king_moves = [(-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1)]
        for dr, dc in king_moves:
            r, c = row + dr, col + dc
            if 0 <= r < 8 and 0 <= c < 8 and not board.is_ally(r, c, color):
                moves.append((r, c))
        # castling
        if not piece['has_moved']:
            # kingside
            if board.castling_rights[f"{color}_kingside"] and board.is_empty(row, col+1) and board.is_empty(row, col+2):
                if not board.is_attacked(row, col, enemy_color) and not board.is_attacked(row, col+1, enemy_color) and not board.is_attacked(row, col+2, enemy_color):
                    moves.append((row, col+2))
            # queenside
            if board.castling_rights[f"{color}_queenside"] and board.is_empty(row, col-1) and board.is_empty(row, col-2) and board.is_empty(row, col-3):
                if not board.is_attacked(row, col, enemy_color) and not board.is_attacked(row, col-1, enemy_color) and not board.is_attacked(row, col-2, enemy_color):
                    moves.append((row, col-2))
    return moves