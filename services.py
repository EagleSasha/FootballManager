from __future__ import annotations
from typing import List, Dict, Optional
from datetime import date

from models import Player, Stadium, Game, GameResult
from dal import DataContext


class PlayerService:
    def __init__(self, ctx: DataContext):
        self.ctx = ctx

    # 1.1 додати гравця
    def add_player(self, first_name: str, last_name: str, birth_date: date,
                   status: str, health_status: str, salary: float) -> Player:
        pid = self.ctx.next_player_id()
        player = Player(
            id=pid,
            first_name=first_name,
            last_name=last_name,
            birth_date=birth_date,
            status=status,
            health_status=health_status,
            salary=salary,
        )
        self.ctx.players[pid] = player
        return player

    # 1.2 видалити гравця
    def remove_player(self, player_id: int) -> bool:
        return self.ctx.players.pop(player_id, None) is not None

    # 1.3 змінити дані гравця (1.3.1–1.3.6)
    def update_player(self, player_id: int, *,
                      first_name: Optional[str] = None,
                      last_name: Optional[str] = None,
                      birth_date: Optional[date] = None,
                      status: Optional[str] = None,
                      health_status: Optional[str] = None,
                      salary: Optional[float] = None) -> bool:
        player = self.ctx.players.get(player_id)
        if not player:
            return False
        if first_name is not None:
            player.first_name = first_name
        if last_name is not None:
            player.last_name = last_name
        if birth_date is not None:
            player.birth_date = birth_date
        if status is not None:
            player.status = status
        if health_status is not None:
            player.health_status = health_status
        if salary is not None:
            player.salary = salary
        return True

    # 1.4 переглянути інформацію про гравця
    def get_player(self, player_id: int) -> Optional[Player]:
        return self.ctx.players.get(player_id)

    # 1.5 переглянути список гравців
    def list_players(self) -> List[Player]:
        return list(self.ctx.players.values())

    # 4.1 пошук гравця за ім’ям або прізвищем
    def search_by_name(self, keyword: str) -> List[Player]:
        kw = keyword.lower()
        return [
            p for p in self.ctx.players.values()
            if kw in p.first_name.lower() or kw in p.last_name.lower()
        ]


class StadiumService:
    def __init__(self, ctx: DataContext):
        self.ctx = ctx

    # 3.1 додати стадіон
    def add_stadium(self, name: str, seats: int,
                    price_per_seat: float) -> Stadium:
        sid = self.ctx.next_stadium_id()
        stadium = Stadium(
            id=sid, name=name, seats=seats, price_per_seat=price_per_seat
        )
        self.ctx.stadiums[sid] = stadium
        return stadium

    # 3.2 видалити стадіон
    def remove_stadium(self, stadium_id: int) -> bool:
        return self.ctx.stadiums.pop(stadium_id, None) is not None

    # 3.3 змінити дані стадіону
    def update_stadium(self, stadium_id: int, *,
                       seats: Optional[int] = None,
                       price_per_seat: Optional[float] = None,
                       name: Optional[str] = None) -> bool:
        stadium = self.ctx.stadiums.get(stadium_id)
        if not stadium:
            return False
        if seats is not None:
            stadium.seats = seats
        if price_per_seat is not None:
            stadium.price_per_seat = price_per_seat
        if name is not None:
            stadium.name = name
        return True

    # 3.4 переглянути інформацію про стадіон
    def get_stadium(self, stadium_id: int) -> Optional[Stadium]:
        return self.ctx.stadiums.get(stadium_id)

    # список стадіонів
    def list_stadiums(self) -> List[Stadium]:
        return list(self.ctx.stadiums.values())

    # 4.3 пошук стадіону за назвою
    def search_by_name(self, keyword: str) -> List[Stadium]:
        kw = keyword.lower()
        return [
            s for s in self.ctx.stadiums.values()
            if kw in s.name.lower()
        ]


class GameService:
    def __init__(self, ctx: DataContext):
        self.ctx = ctx

    # 2.1 додати гру
    def add_game(self, date_: date, opponent: str,
                 stadium_id: int) -> Game:
        if stadium_id not in self.ctx.stadiums:
            raise ValueError("Стадіон з таким id не існує")
        gid = self.ctx.next_game_id()
        game = Game(
            id=gid, date=date_, opponent=opponent, stadium_id=stadium_id
        )
        self.ctx.games[gid] = game
        return game

    # 2.2 видалити гру
    def remove_game(self, game_id: int) -> bool:
        return self.ctx.games.pop(game_id, None) is not None

    # 2.3 змінити дані гри (2.3.1–2.3.6)
    def add_player_to_game(self, game_id: int, player_id: int) -> bool:
        game = self.ctx.games.get(game_id)
        if not game or player_id not in self.ctx.players:
            return False
        if player_id not in game.player_ids:
            game.player_ids.append(player_id)
        return True

    def remove_player_from_game(self, game_id: int, player_id: int) -> bool:
        game = self.ctx.games.get(game_id)
        if not game:
            return False
        if player_id in game.player_ids:
            game.player_ids.remove(player_id)
            return True
        return False

    def update_game(self, game_id: int, *,
                    date_: Optional[date] = None,
                    stadium_id: Optional[int] = None,
                    spectators: Optional[int] = None,
                    result: Optional[GameResult] = None,
                    opponent: Optional[str] = None) -> bool:
        game = self.ctx.games.get(game_id)
        if not game:
            return False
        if date_ is not None:
            game.date = date_
        if stadium_id is not None:
            if stadium_id not in self.ctx.stadiums:
                raise ValueError("Стадіон з таким id не існує")
            game.stadium_id = stadium_id
        if spectators is not None:
            game.spectators = spectators
        if result is not None:
            game.result = result
        if opponent is not None:
            game.opponent = opponent
        return True

    # 2.4 переглянути інформацію про гру
    def get_game(self, game_id: int) -> Optional[Game]:
        return self.ctx.games.get(game_id)

    # 2.5 список ігор
    def list_games(self) -> List[Game]:
        return list(self.ctx.games.values())

    # 2.5.1 сортування за датою
    def sort_by_date(self) -> List[Game]:
        return sorted(self.ctx.games.values(), key=lambda g: g.date)

    # 2.5.2 сортування за результатом на 4 частини
    def group_by_result(self) -> Dict[GameResult, List[Game]]:
        grouped: Dict[GameResult, List[Game]] = {
            GameResult.WON: [],
            GameResult.LOST: [],
            GameResult.DRAW: [],
            GameResult.NOT_PLAYED: [],
        }
        for g in self.ctx.games.values():
            grouped[g.result].append(g)
        return grouped

    # 4.2 пошук гри за датою та назвою команди-противника
    def search_games(self, *,
                     date_: Optional[date] = None,
                     opponent_keyword: Optional[str] = None) -> List[Game]:
        games = list(self.ctx.games.values())
        if date_ is not None:
            games = [g for g in games if g.date == date_]
        if opponent_keyword:
            kw = opponent_keyword.lower()
            games = [g for g in games if kw in g.opponent.lower()]
        return games
