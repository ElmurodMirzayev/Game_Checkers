from dataclasses import dataclass

@dataclass
class Piece:
    color: tuple[int, int, int]
    king: bool = False
    direction: int = None
    allowed_capture_poss: list[tuple[int, int]] | None = None


@dataclass
class GameState:
    board: list[list[Piece]]
    current_player: str
    can_switch_turn: True
    selected_square: tuple[int, int] | None = None
    forced_piece: tuple[int, int] | None = None
    highlighting_square_pos: tuple[int, int] | None = None
    game_over: bool = False
    
    


