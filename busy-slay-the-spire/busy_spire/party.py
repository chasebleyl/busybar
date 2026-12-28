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
    WUPPY = "Wuppy"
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
    `is_dying` is false when something will revive them, however large `hp_loss` is.
    `is_awaited` means everyone else has ended their turn.
    """

    character: Character
    hp: int
    max_hp: int
    block: int
    hp_loss: int
    extra_block: tuple = ()
    is_dying: bool = False
    is_awaited: bool = False


@dataclass(frozen=True)
class Traveler:
    """One player between fights.

    `damage_dealt` covers the whole run. `is_awaited` means the whole group is waiting on only them.
    """

    character: Character
    hp: int
    max_hp: int
    gold: int
    damage_dealt: int
    is_awaited: bool = False
