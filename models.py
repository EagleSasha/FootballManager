from __future__ import annotations
from dataclasses import dataclass, field, asdict
from datetime import date
from enum import Enum
from typing import List, Dict, Any


class GameResult(str, Enum):
    WON = "Виграні"
    LOST = "Програні"
    DRAW = "Нічиї"
    NOT_PLAYED = "Ще не проведені"


@dataclass
class Player:
    id: int
    first_name: str
    last_name: str
    birth_date: date
    status: str
    health_status: str
    salary: float

    def to_dict(self) -> Dict[str, Any]:
        d = asdict(self)
        d["birth_date"] = self.birth_date.isoformat()
        return d

    @staticmethod
    def from_dict(data: Dict[str, Any]) -> "Player":
        return Player(
            id=int(data["id"]),
            first_name=data["first_name"],
            last_name=data["last_name"],
            birth_date=date.fromisoformat(data["birth_date"]),
            status=data["status"],
            health_status=data["health_status"],
            salary=float(data["salary"]),
        )


@dataclass
class Stadium:
    id: int
    name: str
    seats: int
    price_per_seat: float

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

    @staticmethod
    def from_dict(data: Dict[str, Any]) -> "Stadium":
        return Stadium(
            id=int(data["id"]),
            name=data["name"],
            seats=int(data["seats"]),
            price_per_seat=float(data["price_per_seat"]),
        )


@dataclass
class Game:
    id: int
    date: date
    opponent: str
    stadium_id: int
    spectators: int = 0
    result: GameResult = GameResult.NOT_PLAYED
    player_ids: List[int] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.id,
            "date": self.date.isoformat(),
            "opponent": self.opponent,
            "stadium_id": self.stadium_id,
            "spectators": self.spectators,
            "result": self.result.value,
            "player_ids": list(self.player_ids),
        }

    @staticmethod
    def from_dict(data: Dict[str, Any]) -> "Game":
        return Game(
            id=int(data["id"]),
            date=date.fromisoformat(data["date"]),
            opponent=data["opponent"],
            stadium_id=int(data["stadium_id"]),
            spectators=int(data.get("spectators", 0)),
            result=GameResult(data.get("result", GameResult.NOT_PLAYED.value)),
            player_ids=list(map(int, data.get("player_ids", []))),
        )
