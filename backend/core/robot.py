from dataclasses import dataclass


@dataclass
class Robot:
    id: str  # "R1", "R2"...
    start: tuple  # (row, col)
    battery: int  # pin ban đầu
    can_enter_hazard: bool  # có được vào ô H không
