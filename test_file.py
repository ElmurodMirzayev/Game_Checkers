from mainv2 import make_board, make_pieces
from mainv2 import *

red_piece = Piece(RED_PIECE_COLOR, False, 1)
blue_piece = Piece(BLUE_PIECE_COLOR, False, -1)


board = make_board(8, 8)

board[0][1] = red_piece

for _ in board:
    print(_)

def testi_making_board():
    pass
    


