from dataclasses import dataclass
from enum import Enum


class Character(Enum):
    IRONCLAD = "Ironclad"
    SILENT = "Silent"
    REGENT = "Regent"
    NECROBINDER = "Necrobinder"
    DEFECT = "Defect"
    FOOL = "Fool"
    OTHER = "Other"


class BlockSource(Enum):
    OSTY = "Osty"
    FROST = "Frost"
    OTHER = "Other"


@dataclass(frozen=True)
class ExtraBlock:
    source: BlockSource
    amount: int


@dataclass(frozen=True)
class Player:
    """One player's outlook for the coming enemy turn.

    `hp_loss` is what gets past both kinds of protection. `extra_block` is what other
    sources will absorb, whoever the character is, and is not included in `block`.
    """

    character: Character
    hp: int
    max_hp: int
    block: int
    hp_loss: int
    extra_block: tuple = ()

    @property
    def is_dying(self):
        return 0 < self.hp <= self.hp_loss


@dataclass(frozen=True)
class Traveler:
    """One player between fights. `is_awaited` means the whole group is waiting on only them."""

    character: Character
    hp: int
    max_hp: int
    gold: int
    is_awaited: bool = False
