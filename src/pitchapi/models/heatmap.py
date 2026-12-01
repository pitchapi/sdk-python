"""Binned activity grids: where each team and player acted in a match."""

from dataclasses import dataclass, field
from typing import List, Optional

from .common import AdvancedPlayerRef, TeamNameRef

# One [cell_x, cell_y, actions] triple. A plain list rather than a dataclass:
# the payload holds thousands of these and the API deliberately ships them as
# bare arrays, so building an object per cell would cost more than it explains.
HeatmapCell = List[int]


@dataclass
class HeatmapGrid:
    """The frame the cells are counted in.

    Without it the cells are unreadable. ``cell_x`` 0 is not "the left end of
    the pitch": in the ``acting_ltr`` frame it is the acting team's own goal
    line and 15 the opponent's, for both teams and in both halves. Pass
    ``frame="home_ltr"`` to :meth:`Matches.heatmaps` to have both teams turned
    onto one pitch server-side instead.
    """

    length: int = 16
    width: int = 12
    #: The orientation actually served, echoed so a response is
    #: self-describing whether or not the request named one.
    frame: str = "acting_ltr"
    cell_length_m: float = 0.0
    cell_width_m: float = 0.0


@dataclass
class TeamHeatmap:
    team: TeamNameRef
    #: ``"home"`` or ``"away"``. Cells are in this team's own attacking frame
    #: either way; the side is what lets you mirror one of them to draw both on
    #: a single pitch.
    side: str = ""
    actions: int = 0
    # Sparse: a cell with no activity is absent rather than zero, which is most
    # of the 192. Expand to a dense grid client-side if you need one.
    cells: List[HeatmapCell] = field(default_factory=list)


@dataclass
class PlayerHeatmap:
    player: AdvancedPlayerRef
    team: Optional[TeamNameRef] = None
    #: The player's team's side, repeated so a caller iterating players alone
    #: does not have to join back to teams to orient them.
    side: str = ""
    # A raw count for the match, not per-90: a substitute's grid is thinner
    # than a starter's for reasons that are about minutes, not involvement.
    actions: int = 0
    cells: List[HeatmapCell] = field(default_factory=list)


@dataclass
class MatchHeatmaps:
    """Response of ``GET /v1/matches/{id}/heatmaps``.

    Match level only — there is no season or cross-match aggregate behind this.
    """

    match_id: str
    grid: Optional[HeatmapGrid] = None
    # Both teams, home first.
    teams: List[TeamHeatmap] = field(default_factory=list)
    # Ordered by involvement, busiest first.
    players: List[PlayerHeatmap] = field(default_factory=list)
