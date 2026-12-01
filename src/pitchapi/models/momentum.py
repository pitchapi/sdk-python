"""Possession-momentum timeline."""

from dataclasses import dataclass, field
from typing import List


@dataclass
class MomentumPoint:
    minute: float
    value: float


@dataclass
class Momentum:
    match_id: str
    points: List[MomentumPoint] = field(default_factory=list)
