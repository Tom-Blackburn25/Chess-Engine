import tkinter as tk
import winsound
import time
from tkinter import messagebox

class ChessGUI:
    def __init__(self, root):
        self.root = root
        from board import Board
        self.board = Board()
        self.current_turn = 'white'
        self.selected = None
        self.checkmate_color = None
        self.last_moved = None
        self.square_size = 50
        self.canvas = tk.Canvas(root, width=400, height=400)
        self.canvas.pack(fill=tk.BOTH, expand=True)
        self.root.geometry("500x500")
        self.root.bind('<Configure>', self.on_resize)
        self.draw_board()
        self.canvas.bind('<Button-1>', self.on_click)

    def on_resize(self, event):
        if event.widget == self.root:
            width = event.width
            height = event.height
            self.square_size = max(1, min(width, height) // 8)
            self.canvas.config(width=width, height=height)
            self.draw_board()

    def draw_board(self):
        self.canvas.delete('all')
        colors = ['#f0d9b5', '#b58863']
        piece_symbols = {
            'king': ('♔', '♚'),
            'queen': ('♕', '♛'),
            'rook': ('♖', '♜'),
            'bishop': ('♗', '♝'),
            'knight': ('♘', '♞'),
            'pawn': ('♙', '♟')
        }
        for row in range(8):
            for col in range(8):
                x1, y1 = col * self.square_size, row * self.square_size
                x2, y2 = x1 + self.square_size, y1 + self.square_size
                color = colors[(row+col)%2]
                self.canvas.create_rectangle(x1, y1, x2, y2, fill=color)
                piece = self.board.get_piece(row, col)
                if piece['piece']:
                    symbol = piece_symbols[piece['piece']][0 if piece['color'] == 'white' else 1]
                    self.canvas.create_text(x1 + self.square_size//2, y1 + self.square_size//2, text=symbol, font=('Arial', self.square_size//2))
        if self.selected:
            r, c = self.selected
            x1, y1 = c * self.square_size, r * self.square_size
            x2, y2 = x1 + self.square_size, y1 + self.square_size
            self.canvas.create_rectangle(x1, y1, x2, y2, outline='red', width=3)
            # highlight possible moves
            legal_moves = self.board.get_legal_moves(r, c)
            for move_r, move_c in legal_moves:
                mx1, my1 = move_c * self.square_size, move_r * self.square_size
                mx2, my2 = mx1 + self.square_size, my1 + self.square_size
                self.canvas.create_oval(mx1 + self.square_size//4, my1 + self.square_size//4, mx2 - self.square_size//4, my2 - self.square_size//4, fill='green', outline='')
        if self.checkmate_color:
            # highlight losing king
            for r in range(8):
                for c in range(8):
                    piece = self.board.get_piece(r, c)
                    if piece['piece'] == 'king' and piece['color'] == self.checkmate_color:
                        x1, y1 = c * self.square_size, r * self.square_size
                        x2, y2 = x1 + self.square_size, y1 + self.square_size
                        self.canvas.create_rectangle(x1, y1, x2, y2, outline='red', width=5)
                        break
            # highlight winning king
            winning_color = 'black' if self.checkmate_color == 'white' else 'white'
            for r in range(8):
                for c in range(8):
                    piece = self.board.get_piece(r, c)
                    if piece['piece'] == 'king' and piece['color'] == winning_color:
                        x1, y1 = c * self.square_size, r * self.square_size
                        x2, y2 = x1 + self.square_size, y1 + self.square_size
                        self.canvas.create_rectangle(x1, y1, x2, y2, outline='gold', width=5)
                        break
            # highlight last moved piece
            if self.last_moved:
                r, c = self.last_moved
                x1, y1 = c * self.square_size, r * self.square_size
                x2, y2 = x1 + self.square_size, y1 + self.square_size
                self.canvas.create_rectangle(x1, y1, x2, y2, outline='gold', width=5)

    def on_click(self, event):
        col = event.x // self.square_size
        row = event.y // self.square_size
        if col >= 8 or row >= 8 or col < 0 or row < 0:
            return
        if self.selected:
            from_r, from_c = self.selected
            if (row, col) in self.board.get_legal_moves(from_r, from_c):
                captured = self.board.get_piece(row, col)['piece'] is not None
                piece = self.board.get_piece(from_r, from_c)
                color = piece['color']
                self.board.move_piece(from_r, from_c, row, col)
                self.last_moved = (row, col)
                # update castling rights
                if piece['piece'] == 'king':
                    self.board.castling_rights[f"{color}_kingside"] = False
                    self.board.castling_rights[f"{color}_queenside"] = False
                elif piece['piece'] == 'rook':
                    if from_c == 0:
                        self.board.castling_rights[f"{color}_queenside"] = False
                    elif from_c == 7:
                        self.board.castling_rights[f"{color}_kingside"] = False
                self.current_turn = 'black' if self.current_turn == 'white' else 'white'
                # check for checkmate
                if self.is_checkmate():
                    winner = 'black' if self.current_turn == 'white' else 'white'
                    messagebox.showinfo("Game Over", f"Checkmate! {winner} wins")
                    self.checkmate_color = self.current_turn
                    # play checkmate sound
                    winsound.Beep(300, 200)
                    time.sleep(0.1)
                    winsound.Beep(300, 200)
                    time.sleep(0.1)
                    winsound.Beep(300, 200)
                    self.draw_board()
                self.selected = None
                self.draw_board()
                if captured:
                    winsound.Beep(400, 150)
                    time.sleep(0.05)
                    winsound.Beep(400, 150)  # take sound
                else:
                    winsound.Beep(600, 150)
                    time.sleep(0.05)
                    winsound.Beep(600, 150)  # move sound
            else:
                self.selected = None
                self.draw_board()
        else:
            piece = self.board.get_piece(row, col)
            if piece['piece'] and piece['color'] == self.current_turn:
                self.selected = (row, col)
                self.draw_board()
                winsound.Beep(800, 150)
                time.sleep(0.05)
                winsound.Beep(800, 150)  # select sound

    def is_checkmate(self):
        opponent = self.current_turn
        if not self.board.is_in_check(opponent):
            return False
        for r in range(8):
            for c in range(8):
                piece = self.board.get_piece(r, c)
                if piece['color'] == opponent and self.board.get_legal_moves(r, c):
                    return False
        return True