from __future__ import annotations
import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict

from models import Player, Stadium, Game


@dataclass
class DataContext:
    players: Dict[int, Player] = field(default_factory=dict)
    stadiums: Dict[int, Stadium] = field(default_factory=dict)
    games: Dict[int, Game] = field(default_factory=dict)
    _next_player_id: int = 1
    _next_stadium_id: int = 1
    _next_game_id: int = 1

    @classmethod
    def load(cls, path: str) -> "DataContext":
        file = Path(path)
        if not file.exists():
            return cls()
        with file.open("r", encoding="utf-8") as f:
            raw = json.load(f)
        ctx = cls()
        for p in raw.get("players", []):
            player = Player.from_dict(p)
            ctx.players[player.id] = player
        for s in raw.get("stadiums", []):
            stadium = Stadium.from_dict(s)
            ctx.stadiums[stadium.id] = stadium
        for g in raw.get("games", []):
            game = Game.from_dict(g)
            ctx.games[game.id] = game
        ctx._next_player_id = max(ctx.players.keys(), default=0) + 1
        ctx._next_stadium_id = max(ctx.stadiums.keys(), default=0) + 1
        ctx._next_game_id = max(ctx.games.keys(), default=0) + 1
        return ctx

    def save(self, path: str) -> None:
        file = Path(path)
        data = {
            "players": [p.to_dict() for p in self.players.values()],
            "stadiums": [s.to_dict() for s in self.stadiums.values()],
            "games": [g.to_dict() for g in self.games.values()],
        }
        with file.open("w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    def next_player_id(self) -> int:
        nid = self._next_player_id
        self._next_player_id += 1
        return nid

    def next_stadium_id(self) -> int:
        nid = self._next_stadium_id
        self._next_stadium_id += 1
        return nid

    def next_game_id(self) -> int:
        nid = self._next_game_id
        self._next_game_id += 1
        return nid
