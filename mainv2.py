# Версия 2

import pygame, sys
from pygame.locals import *
from models import GameState, Piece

# Colors
#                R     G     B
BLACK =         (  0,   0,   0)
WHITE =         (255, 255, 255)
RED =           (255,   0,   0)
BLUE =          (  0,   0, 255)
BRIGHTBLUE =    (  0,  50, 255)
DARKTURQUOISE = (  3,  54,  73)
GREEN =         (  0, 204,   0)
GOLD_COLOR =    (218, 178,  99)
ORANGE =        (255, 165,   0)


# Game settings
WINDOW_WIDTH =  640
WINDOW_HEIGHT = 480
WINDOW_CENTER = (WINDOW_WIDTH // 2-150, WINDOW_HEIGHT // 2-40)
BOARD_WIDTH =     8
BOARD_HEIGHT =    8
TILE_SIZE =      40
FPS =            30
BGCOLOR = DARKTURQUOISE
X_MARGIN = (WINDOW_WIDTH - BOARD_WIDTH*TILE_SIZE) // 2
Y_MARGIN = (WINDOW_HEIGHT - BOARD_HEIGHT*TILE_SIZE) // 2


# Settings of pieces
WHITE_BLANK = WHITE
BLACK_BLANK = BLACK
HIGHLIGHT_COLOR = GOLD_COLOR
BLUE_PIECE_COLOR = BLUE
RED_PIECE_COLOR = RED
FIRST_PLAYER = BLUE_PIECE_COLOR
SECOND_PLAYER = RED_PIECE_COLOR
NUM_OF_RED_PIECE = 12
NUM_OF_BLUE_PIECE =12
RADIUS_OF_PIECE = 20





def main():
    global FPSCLOCK, DISPLAYSURF, FONT

    pygame.init()
    FPSCLOCK = pygame.time.Clock()
    DISPLAYSURF = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
    FONT = pygame.font.SysFont("Arial", 40)
    pygame.display.set_caption("Shashka o'yini")
    DISPLAYSURF.fill(BGCOLOR)



    game_state = GameState(
        board=make_board(BOARD_WIDTH, BOARD_HEIGHT), 
        current_player=FIRST_PLAYER, 
        can_switch_turn=True,
        selected_square=None, 
        forced_piece=None,
        highlighting_square_pos = None,
        game_over = False
    )

    make_pieces(game_state.board)

    running = True
    while running:
        
        draw_board(game_state.board)
        draw_pieces(game_state.board)

        check_for_quit()
        for event in pygame.event.get():
            if event.type == MOUSEBUTTONUP:
                if game_state.selected_square is None:
                    game_state.selected_square = get_square_pos_at_pos(event.pos)
                    if game_state.selected_square is None:
                        game_state.selected_square = None
                    elif is_inside(game_state.selected_square, game_state.board) and is_empty(game_state.selected_square, game_state.board) or not is_inside(game_state.selected_square, game_state.board):
                        game_state.selected_square = None
                else:
                    second_selected_square = get_square_pos_at_pos(event.pos) 

                    if is_valid_move(second_selected_square, game_state.selected_square, game_state.board) and is_current_player_turn( game_state.selected_square, game_state.current_player, game_state.board) and is_moving_by_allowed(game_state.current_player, second_selected_square, game_state.selected_square, game_state.board):
                        move_piece(second_selected_square, game_state.selected_square, game_state.board)
                        middle_enemy_pos = get_middle_piece_pos(second_selected_square, game_state.selected_square, game_state.board)
                        if middle_enemy_pos:
                            removing_piece(middle_enemy_pos, game_state.board)
                            
                            set_capture_moves(game_state.current_player, game_state.board)
                            if is_there_allowed_moves(second_selected_square, game_state.board):
                                game_state.can_switch_turn = False
                            else:
                                game_state.can_switch_turn = True
                        else:
                            game_state.can_switch_turn = True

                        
                        if game_state.can_switch_turn:
                            switch_player(game_state)
                        set_capture_moves(game_state.current_player, game_state.board)

                        # Checking winning
                        if not are_there_pieces_or_possible_moves(game_state.current_player, game_state.board):
                            game_state.game_over = True
                            
                        
                    
                    game_state.selected_square = None
                

                
            elif event.type == MOUSEMOTION:
                game_state.highlighting_square_pos = get_square_pos_at_pos(event.pos)
        
        
        if game_state.game_over:
            show_game_over_for(game_state)

        if game_state.highlighting_square_pos:
            
            DISPLAYSURF.fill(BGCOLOR)
            draw_board(game_state.board)
            draw_pieces(game_state.board)
            highlighting_square(game_state.highlighting_square_pos, game_state.board)
        
        if game_state.selected_square:
            highlighting_square(game_state.selected_square, game_state.board)

        piece_pos_at_the_end = get_piece_at_the_end_pos(game_state.board)
        if piece_pos_at_the_end:
            make_king(piece_pos_at_the_end, game_state.board)


        pygame.display.update()
        FPSCLOCK.tick(FPS)

def show_game_over_for(game_state):
    if game_state.current_player == RED_PIECE_COLOR:
        text_game_over = FONT.render(f"Game Over Red piece lost", True, ORANGE)
    else:
        text_game_over = FONT.render(f"Game Over Blue piece lost", True, ORANGE)
    game_state.selected_square = None
    game_state.highlighting_square_pos = None
    DISPLAYSURF.blit(text_game_over, WINDOW_CENTER)
    pygame.display.update()
    FPSCLOCK.tick(FPS)

def are_there_pieces_or_possible_moves(current_player, board):
    are_there_pieces = False
    are_there_possible_moves = False
    for row in range(len(board)):
        for col in range(len(board[0])):
            if not is_empty((col, row), board):
                if board[row][col].color == current_player:
                    are_there_pieces = True
                    break
        if are_there_pieces:
            break
    
    if are_there_pieces:
        for row in range(len(board)):
            for col in range(len(board[0])):
                if not is_empty((col, row), board) and board[row][col].color == current_player:
                    if is_there_allowed_moves((col, row), board) or is_there_possible_moves((col, row), board):
                        are_there_possible_moves = True
                        break


    if are_there_possible_moves:
        return True
    return False

        

def is_there_possible_moves(selected_square, board):
    direction = board[selected_square[1]][selected_square[0]].direction
    x_movements = (-1, 1)
    
    for x_m in x_movements:
        x = selected_square[0]+x_m
        y = selected_square[1]+direction
        if is_inside((x, y), board):
            if board[y][x] is None:
                return True
    
    return False


                
        

def highlighting_square(highlight_square_pos, board):
    left, top = get_left_top_pos(highlight_square_pos)
    pygame.draw.rect(DISPLAYSURF, HIGHLIGHT_COLOR, (left-3, top-3, TILE_SIZE+6, TILE_SIZE+6), 3, 10)

def make_king(square_pos, board):
    board[square_pos[1]][square_pos[0]].king = True

def get_piece_at_the_end_pos(board):
    i = 0
    for j in range(len(board[0])):
        if not is_empty((j, i), board):
            if board[i][j].direction == -1:
                return (j, i)
    
    i = len(board[0])-1
    for j in range(len(board[0])):
        if not is_empty((j, i), board):
            if board[i][j].direction == 1:
                return (j, i)
    
    return None

def is_moving_by_allowed(current_player, second_selected_square, selected_square, board):
    allowed_moves = {}
    for row in range(len(board)):
        for col in range(len(board[row])):
            if not is_empty((col, row), board) and board[row][col].color == current_player:
                if board[row][col].allowed_capture_poss != []:
                    allowed_moves[(col, row)] = board[row][col].allowed_capture_poss
    
    if allowed_moves == {}:
        return True
    for key, items in allowed_moves.items():
        if selected_square == key:
            if second_selected_square in items:
                return True
    
    
    return False
                
    


def is_there_allowed_moves(square_pos, board):
    if board[square_pos[1]][square_pos[0]].allowed_capture_poss != []:
        return True
    return False

def set_capture_moves(current_player, board):
    for row in range(len(board)):
        for col in range(len(board[row])):
            if not is_empty((col, row), board) and is_current_player((col, row), current_player, board):
                board[row][col].allowed_capture_poss = []
                allowed_moves = get_capture_positions((col, row), current_player, board)
                if allowed_moves:
                    for allowed_move in allowed_moves:
                        move_piece(allowed_move, (col, row), board)
                        middle_enemy_pos = get_middle_piece_pos(allowed_move, (col, row), board)
                        save_piece = board[middle_enemy_pos[1]][middle_enemy_pos[0]]
                        removing_piece(middle_enemy_pos, board)
                        if get_capture_positions(allowed_move, current_player, board):
                            board[allowed_move[1]][allowed_move[0]].allowed_capture_poss.append(allowed_move)

                        board[middle_enemy_pos[1]][middle_enemy_pos[0]] = save_piece
                        move_piece((col, row), allowed_move, board)
                    
                    if board[row][col].allowed_capture_poss == []:
                        board[row][col].allowed_capture_poss.extend(allowed_moves)
                    
                    
                    

def is_current_player(square_pos, current_player, board):
    if board[square_pos[1]][square_pos[0]].color == current_player:
        return True
    return False

def get_capture_positions(square_pos, current_player, board):
    directions = [(1, 1), (1, -1), (-1, 1), (-1, -1)]
    allowed_moves: list[tuple[int, int]] = []
    if is_king(square_pos, board):
        for direction in directions:
            dx = direction[0]
            dy = direction[1]
            next_square_position = (square_pos[0]+dx, square_pos[1]+dy)
            was_there_enemy = False
            while True:
                if is_inside(next_square_position, board) and not is_empty(next_square_position, board) and not is_friend(square_pos, next_square_position, board) or was_there_enemy and is_inside(next_square_position, board) and is_empty(next_square_position, board):
                    dx += direction[0]
                    dy += direction[1]
                    next_square_position = (square_pos[0]+dx, square_pos[1]+dy)
                    was_there_enemy = True
                    if is_inside(next_square_position, board) and is_empty(next_square_position, board):
                        allowed_moves.append(next_square_position)
                elif is_inside(next_square_position, board) and is_empty(next_square_position, board):
                    dx += direction[0]
                    dy += direction[1]
                    next_square_position = (square_pos[0]+dx, square_pos[1]+dy)
                    continue
                else:
                    break 
                
    else:
        for direction in directions:
            dx = direction[0]
            dy = direction[1]
            next_square_position = (square_pos[0]+dx, square_pos[1]+dy)
            
            if is_inside(next_square_position, board) and not is_empty(next_square_position, board) and not is_friend(square_pos, next_square_position, board):
                dx += direction[0]
                dy += direction[1]
                next_square_position = (square_pos[0]+dx, square_pos[1]+dy)
                if is_inside(next_square_position, board) and is_empty(next_square_position, board):
                    allowed_moves.append(next_square_position)
    
    return allowed_moves


    
def is_inside(square_pos, board):
    if 0 <= square_pos[0] < len(board[0]) and 0 <= square_pos[1] < len(board):
        return True
    return False


def is_empty(square_pos, board):
    if board[square_pos[1]][square_pos[0]] is None:
        return True
    return False


def switch_player(game_state: GameState):
    game_state.current_player = get_next_player(game_state.current_player)


def get_next_player(current_player):
    if current_player == FIRST_PLAYER:
        return SECOND_PLAYER
    return FIRST_PLAYER


def is_current_player_turn(piece_pos, current_player, board):
    if board[piece_pos[1]][piece_pos[0]].color == current_player:
        return True
    return False


def removing_piece(middle_enemy_pos, board):
    board[middle_enemy_pos[1]][middle_enemy_pos[0]] = None


def get_middle_piece_pos(second_selected_square, first_selected_square, board):
    dx = second_selected_square[0] - first_selected_square[0]
    dy = second_selected_square[1] - first_selected_square[1]

    if abs(dx) <= 1 or abs(dy) <= 1:
        return None 

    step_dx = abs(dx)//dx
    step_dy = abs(dy)//dy

    while abs(step_dx) <= abs(dx) or abs(step_dy) <= abs(dy):
        if is_there_enemy((first_selected_square[0]+step_dx, first_selected_square[1]+step_dy), board):
            return (first_selected_square[0]+step_dx, first_selected_square[1]+step_dy)
        step_dx += abs(dx)//dx
        step_dy += abs(dy)//dy


def get_all_middle_pieces_pos(second_selected_square, first_selected_square, board):
    dx = second_selected_square[0] - first_selected_square[0]
    dy = second_selected_square[1] - first_selected_square[1]

    if abs(dx) <= 1 or abs(dy) <= 1:
        return None 

    step_dx = abs(dx)//dx
    step_dy = abs(dy)//dy
    poss = []
    while abs(step_dx) <= abs(dx) or abs(step_dy) <= abs(dy):
        if is_there_enemy((first_selected_square[0]+step_dx, first_selected_square[1]+step_dy), board):
            poss.append((first_selected_square[0]+step_dx, first_selected_square[1]+step_dy))
        step_dx += abs(dx)//dx
        step_dy += abs(dy)//dy

    return poss


def move_piece(second_pos, first_pos, board):
    board[second_pos[1]][second_pos[0]] = board[first_pos[1]][first_pos[0]]
    board[first_pos[1]][first_pos[0]] = None

def copy_piece_to_pos(second_pos, first_pos, board):
    board[second_pos[1]][second_pos[0]] = board[first_pos[1]][first_pos[0]]
    

def is_valid_move(second_pos, first_pos, board):  
    dx = second_pos[0] - first_pos[0]
    dy = second_pos[1] - first_pos[1]
    middle_piece_pos = get_middle_piece_pos(second_pos, first_pos, board)
    all_middle_pieces_pos = get_all_middle_pieces_pos(second_pos, first_pos, board)
    if not is_diagonal(dx, dy):
        return False
    if is_there_enemy(second_pos, board):
        return False
    if not is_direction_right(dy, first_pos, board) and not middle_piece_pos and not is_king(first_pos, board):
        return False
    if not is_king(first_pos, board):
        if abs(dx) == 2 and abs(dy) == 2:
            if is_friend(middle_piece_pos, first_pos, board):
                return False
        elif abs(dx) != 1 and abs(dy) != 1:
            return False
    else:
        count_enemy = 0
        if all_middle_pieces_pos:
            for piece_pos in all_middle_pieces_pos:
                if is_friend(piece_pos, first_pos, board):
                    return False
                else:
                    count_enemy += 1
            if count_enemy > 1:
                return False


    return True


def is_friend(pos1, pos2, board):
    if board[pos1[1]][pos1[0]].color == board[pos2[1]][pos2[0]].color:
        return True
    return False


def is_king(square_pos, board):
    if board[square_pos[1]][square_pos[0]].king == True:
        return True
    return False


def is_direction_right(dy, first_pos, board):
    dy = abs(dy)//dy
    if board[first_pos[1]][first_pos[0]].direction == dy:
        return True
    return False


def is_there_enemy(square_pos, board):
    if board[square_pos[1]][square_pos[0]]:
        return True
    return False


def is_diagonal(dx, dy):
    if abs(dx) == abs(dy):
        return True
    return False


def get_square_pos_at_pos(pos: tuple[int, int]) -> tuple[int, int] | None:
    if is_pos_inside(pos):
        square_x = (pos[0]-X_MARGIN)//TILE_SIZE
        square_y = (pos[1]-Y_MARGIN)//TILE_SIZE
        return (square_x, square_y)
    return None


def is_pos_inside(pos: tuple[int, int]) -> bool:
    x, y = pos
    if X_MARGIN <= x < X_MARGIN+TILE_SIZE*BOARD_WIDTH and Y_MARGIN <= y < Y_MARGIN+TILE_SIZE*BOARD_HEIGHT:
        return True
    return False


def draw_pieces(board):
    for row in range(len(board)):
        for col in range(len(board[row])):
            piece = board[row][col]
            if isinstance(piece, Piece):
                left, top = get_left_top_pos((col, row))
                if piece.king == True:
                    pygame.draw.circle(DISPLAYSURF, piece.color, (left+RADIUS_OF_PIECE, top+RADIUS_OF_PIECE), RADIUS_OF_PIECE)
                    pygame.draw.circle(DISPLAYSURF, WHITE, (left+RADIUS_OF_PIECE, top+RADIUS_OF_PIECE), RADIUS_OF_PIECE-10)
                else:
                    pygame.draw.circle(DISPLAYSURF, piece.color, (left+RADIUS_OF_PIECE, top+RADIUS_OF_PIECE), RADIUS_OF_PIECE)


def check_for_quit():
    for event in pygame.event.get(QUIT):
        terminate()
        pygame.event.post(QUIT)


def terminate():
    pygame.quit()
    sys.exit()


def get_left_top_pos(square_pos: tuple[int, int]):
    board_col, boardy_row = square_pos
    left = X_MARGIN + board_col*TILE_SIZE
    top = Y_MARGIN + boardy_row*TILE_SIZE
    return (left, top)


def draw_board(board):
    color = WHITE_BLANK
    for row in range(len(board)):
        for col in range(len(board[row])):
            if (row + col) % 2 == 0:
                color = BLACK_BLANK
            else:
                color = WHITE_BLANK
            left, top = get_left_top_pos((col, row))
            pygame.draw.rect(DISPLAYSURF, color, (left, top, TILE_SIZE, TILE_SIZE))


def make_pieces(board):
    num_of_red_piece = NUM_OF_RED_PIECE
    num_of_blue_piece = NUM_OF_BLUE_PIECE

    # Prepering red pieces
    for row in range(len(board)):
        for col in range(len(board[row])):
            if (row + col) % 2 == 0 and num_of_red_piece:
                piece = Piece(RED_PIECE_COLOR, False, 1, [])
                board[row][col] = piece
                num_of_red_piece -= 1
    
    # Prepering blue pieces
    for row in range(BOARD_HEIGHT//2+1, len(board)):
        for col in range(len(board[row])):
            if (row+col) % 2 == 0 and num_of_blue_piece:
                piece = Piece(BLUE_PIECE_COLOR, False, -1, [])
                board[row][col] = piece
                num_of_blue_piece -= 1


def make_board(cols, rows):
    new_board = []
    for row in range(rows):
        column = [None] * cols
        new_board.append(column)
    return new_board


if __name__ == "__main__":
    main()