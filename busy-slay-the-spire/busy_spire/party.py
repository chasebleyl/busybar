from dataclasses import dataclass
from enum import Enum


class Character(Enum):
    IRONCLAD = "Ironclad"
    SILENT = "Silent"
    REGENT = "Regent"
    NECROBINDER = "Necrobinder"
    DEFECT = "Defect"
    FOOL = "Fool"


@dataclass(frozen=True)
class Player:
    """One player's outlook for the coming enemy turn.

    `hp_loss` is what gets past both kinds of protection. `companion_block` is what
    Frost orbs or Osty will absorb, and is not included in `block`.
    """

    character: Character
    hp: int
    block: int
    hp_loss: int
    companion_block: int = 0

    @property
    def is_dying(self):
        return self.hp_loss >= self.hp
