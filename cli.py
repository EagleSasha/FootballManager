from __future__ import annotations
from datetime import datetime, date
from typing import Optional

from dal import DataContext
from services import PlayerService, StadiumService, GameService
from models import GameResult, Player, Stadium, Game


DATA_FILE = "football_data.json"


def parse_date_input(prompt: str) -> date:
    while True:
        s = input(prompt)
        try:
            return datetime.strptime(s, "%d.%m.%Y").date()
        except ValueError:
            print("Невірний формат дати. Використовуйте ДД.ММ.РРРР.")


def parse_int(prompt: str) -> int:
    while True:
        try:
            return int(input(prompt))
        except ValueError:
            print("Потрібно ввести ціле число.")


def parse_float(prompt: str) -> float:
    while True:
        try:
            return float(input(prompt).replace(",", "."))
        except ValueError:
            print("Потрібно ввести число.")


def choose_game_result() -> GameResult:
    print("Оберіть результат гри:")
    options = {
        "1": GameResult.WON,
        "2": GameResult.LOST,
        "3": GameResult.DRAW,
        "4": GameResult.NOT_PLAYED,
    }
    for k, v in options.items():
        print(f"{k}. {v.value}")
    while True:
        choice = input("Ваш вибір: ")
        if choice in options:
            return options[choice]
        print("Невірний вибір.")


def print_player(player: Player) -> None:
    print(
        f"[{player.id}] {player.first_name} {player.last_name}, "
        f"дата нар.: {player.birth_date.strftime('%d.%m.%Y')}, "
        f"статус: {player.status}, здоров'я: {player.health_status}, "
        f"зарплата: {player.salary}"
    )


def print_stadium(stadium: Stadium, game_service: GameService) -> None:
    print(
        f"[{stadium.id}] {stadium.name}, місць: {stadium.seats}, "
        f"ціна за місце: {stadium.price_per_seat}"
    )
    games_here = [
        g for g in game_service.list_games() if g.stadium_id == stadium.id
    ]
    if games_here:
        print("  Заплановані ігри:")
        for g in games_here:
            print(
                f"   - {g.date.strftime('%d.%m.%Y')} vs {g.opponent}"
            )
    else:
        print("  Ігор на цьому стадіоні ще немає.")


def print_game(game: Game, player_service: PlayerService,
               stadium_service: StadiumService) -> None:
    stadium = stadium_service.get_stadium(game.stadium_id)
    stadium_name = stadium.name if stadium else f"id={game.stadium_id}"
    print(
        f"[{game.id}] {game.date.strftime('%d.%m.%Y')} vs {game.opponent}, "
        f"стадіон: {stadium_name}, глядачів: {game.spectators}, "
        f"результат: {game.result.value}"
    )
    if game.player_ids:
        print("  Склад:")
        for pid in game.player_ids:
            p = player_service.get_player(pid)
            if p:
                print(f"   - {pid}: {p.first_name} {p.last_name}")
    else:
        print("  Склад ще не визначено.")


def manage_players(player_service: PlayerService, ctx: DataContext):
    while True:
        print("\n--- Управління гравцями ---")
        print("1. Додати гравця")
        print("2. Видалити гравця")
        print("3. Змінити дані гравця")
        print("4. Показати інформацію про гравця")
        print("5. Показати всіх гравців")
        print("0. Назад")
        choice = input("Ваш вибір: ")

        if choice == "0":
            break
        elif choice == "1":
            first_name = input("Ім'я: ")
            last_name = input("Прізвище: ")
            birth_date = parse_date_input("Дата народження (ДД.ММ.РРРР): ")
            status = input("Статус гравця (основа/запас): ")
            health_status = input("Статус здоров'я: ")
            salary = parse_float("Зарплата: ")
            player_service.add_player(
                first_name, last_name, birth_date,
                status, health_status, salary
            )
            ctx.save(DATA_FILE)
            print("Гравця додано.")
        elif choice == "2":
            pid = parse_int("id гравця: ")
            if player_service.remove_player(pid):
                ctx.save(DATA_FILE)
                print("Гравця видалено.")
            else:
                print("Гравця не знайдено.")
        elif choice == "3":
            pid = parse_int("id гравця: ")
            player = player_service.get_player(pid)
            if not player:
                print("Гравця не знайдено.")
                continue
            print("Enter = без змін.")
            new_first = input(f"Нове ім'я ({player.first_name}): ") or None
            new_last = input(f"Нове прізвище ({player.last_name}): ") or None
            bd_str = input(
                f"Нова дата нар. ({player.birth_date.strftime('%d.%m.%Y')}): "
            )
            new_bd: Optional[date] = None
            if bd_str.strip():
                try:
                    new_bd = datetime.strptime(
                        bd_str, "%d.%m.%Y"
                    ).date()
                except ValueError:
                    print("Формат дати невірний. Дата не змінена.")
            new_status = input(f"Новий статус ({player.status}): ") or None
            new_health = input(
                f"Новий стан здоров'я ({player.health_status}): "
            ) or None
            sal_str = input(f"Нова зарплата ({player.salary}): ")
            new_sal = None
            if sal_str.strip():
                try:
                    new_sal = float(sal_str.replace(",", "."))
                except ValueError:
                    print("Зарплату не змінено (помилка введення).")
            player_service.update_player(
                pid,
                first_name=new_first,
                last_name=new_last,
                birth_date=new_bd,
                status=new_status,
                health_status=new_health,
                salary=new_sal,
            )
            ctx.save(DATA_FILE)
            print("Дані гравця оновлено.")
        elif choice == "4":
            pid = parse_int("id гравця: ")
            p = player_service.get_player(pid)
            if p:
                print_player(p)
            else:
                print("Гравця не знайдено.")
        elif choice == "5":
            players = player_service.list_players()
            if not players:
                print("Гравців поки немає.")
            else:
                for p in players:
                    print_player(p)
        else:
            print("Невірний вибір.")


def manage_stadiums(stadium_service: StadiumService,
                    game_service: GameService,
                    ctx: DataContext):
    while True:
        print("\n--- Управління стадіонами ---")
        print("1. Додати стадіон")
        print("2. Видалити стадіон")
        print("3. Змінити дані стадіону")
        print("4. Показати інформацію про стадіон")
        print("5. Показати всі стадіони")
        print("0. Назад")
        choice = input("Ваш вибір: ")

        if choice == "0":
            break
        elif choice == "1":
            name = input("Назва стадіону: ")
            seats = parse_int("Кількість місць: ")
            price = parse_float("Ціна за місце: ")
            stadium_service.add_stadium(name, seats, price)
            ctx.save(DATA_FILE)
            print("Стадіон додано.")
        elif choice == "2":
            sid = parse_int("id стадіону: ")
            if stadium_service.remove_stadium(sid):
                ctx.save(DATA_FILE)
                print("Стадіон видалено.")
            else:
                print("Стадіон не знайдено.")
        elif choice == "3":
            sid = parse_int("id стадіону: ")
            stadium = stadium_service.get_stadium(sid)
            if not stadium:
                print("Стадіон не знайдено.")
                continue
            print("Enter = без змін.")
            new_name = input(f"Нова назва ({stadium.name}): ") or None
            seats_str = input(
                f"Нова кількість місць ({stadium.seats}): "
            )
            new_seats = None
            if seats_str.strip():
                try:
                    new_seats = int(seats_str)
                except ValueError:
                    print("Помилка. Кількість місць не змінено.")
            price_str = input(
                f"Нова ціна за місце ({stadium.price_per_seat}): "
            )
            new_price = None
            if price_str.strip():
                try:
                    new_price = float(price_str.replace(",", "."))
                except ValueError:
                    print("Помилка. Ціну не змінено.")
            stadium_service.update_stadium(
                sid, seats=new_seats,
                price_per_seat=new_price,
                name=new_name
            )
            ctx.save(DATA_FILE)
            print("Дані стадіону оновлено.")
        elif choice == "4":
            sid = parse_int("id стадіону: ")
            stadium = stadium_service.get_stadium(sid)
            if stadium:
                print_stadium(stadium, game_service)
            else:
                print("Стадіон не знайдено.")
        elif choice == "5":
            stadiums = stadium_service.list_stadiums()
            if not stadiums:
                print("Стадіонів ще немає.")
            else:
                for s in stadiums:
                    print_stadium(s, game_service)
        else:
            print("Невірний вибір.")


def manage_single_game(game_service: GameService,
                       player_service: PlayerService,
                       stadium_service: StadiumService,
                       ctx: DataContext,
                       game: Game):
    while True:
        print("\n--- Редагування гри ---")
        print_game(game, player_service, stadium_service)
        print("1. Додати гравця")
        print("2. Видалити гравця")
        print("3. Змінити дату")
        print("4. Змінити стадіон")
        print("5. Змінити кількість глядачів")
        print("6. Ввести результат гри")
        print("7. Змінити назву команди-суперника")
        print("0. Назад")
        choice = input("Ваш вибір: ")

        if choice == "0":
            break
        elif choice == "1":
            pid = parse_int("id гравця: ")
            if game_service.add_player_to_game(game.id, pid):
                ctx.save(DATA_FILE)
                print("Гравця додано до гри.")
            else:
                print("Помилка (немає гри або гравця).")
        elif choice == "2":
            pid = parse_int("id гравця: ")
            if game_service.remove_player_from_game(game.id, pid):
                ctx.save(DATA_FILE)
                print("Гравця видалено з гри.")
            else:
                print("Гравця немає у складі.")
        elif choice == "3":
            new_date = parse_date_input("Нова дата (ДД.ММ.РРРР): ")
            game_service.update_game(game.id, date_=new_date)
            ctx.save(DATA_FILE)
            print("Дату оновлено.")
        elif choice == "4":
            sid = parse_int("Новий id стадіону: ")
            try:
                game_service.update_game(game.id, stadium_id=sid)
                ctx.save(DATA_FILE)
                print("Стадіон оновлено.")
            except ValueError as e:
                print(e)
        elif choice == "5":
            spectators = parse_int("Кількість глядачів: ")
            game_service.update_game(game.id, spectators=spectators)
            ctx.save(DATA_FILE)
            print("Кількість глядачів оновлено.")
        elif choice == "6":
            res = choose_game_result()
            game_service.update_game(game.id, result=res)
            ctx.save(DATA_FILE)
            print("Результат оновлено.")
        elif choice == "7":
            opp = input("Нова назва команди-суперника: ")
            game_service.update_game(game.id, opponent=opp)
            ctx.save(DATA_FILE)
            print("Назву суперника оновлено.")
        else:
            print("Невірний вибір.")


def manage_games(game_service: GameService,
                 player_service: PlayerService,
                 stadium_service: StadiumService,
                 ctx: DataContext):
    while True:
        print("\n--- Управління іграми ---")
        print("1. Додати гру")
        print("2. Видалити гру")
        print("3. Змінити гру")
        print("4. Показати інформацію про гру")
        print("5. Показати всі ігри")
        print("6. Показати ігри, відсортовані за датою")
        print("7. Показати ігри, згруповані за результатом")
        print("0. Назад")
        choice = input("Ваш вибір: ")

        if choice == "0":
            break
        elif choice == "1":
            date_ = parse_date_input("Дата гри (ДД.ММ.РРРР): ")
            opponent = input("Команда-суперник: ")
            sid = parse_int("id стадіону: ")
            try:
                game_service.add_game(date_, opponent, sid)
                ctx.save(DATA_FILE)
                print("Гру додано.")
            except ValueError as e:
                print(e)
        elif choice == "2":
            gid = parse_int("id гри: ")
            if game_service.remove_game(gid):
                ctx.save(DATA_FILE)
                print("Гру видалено.")
            else:
                print("Гру не знайдено.")
        elif choice == "3":
            gid = parse_int("id гри: ")
            game = game_service.get_game(gid)
            if not game:
                print("Гру не знайдено.")
                continue
            manage_single_game(
                game_service, player_service,
                stadium_service, ctx, game
            )
        elif choice == "4":
            gid = parse_int("id гри: ")
            game = game_service.get_game(gid)
            if game:
                print_game(game, player_service, stadium_service)
            else:
                print("Гру не знайдено.")
        elif choice == "5":
            games = game_service.list_games()
            if not games:
                print("Ігор ще немає.")
            else:
                for g in games:
                    print_game(g, player_service, stadium_service)
        elif choice == "6":
            games = game_service.sort_by_date()
            if not games:
                print("Ігор ще немає.")
            else:
                for g in games:
                    print_game(g, player_service, stadium_service)
        elif choice == "7":
            grouped = game_service.group_by_result()
            for res, games in grouped.items():
                print(f"\n=== {res.value} ===")
                if not games:
                    print("  Немає ігор.")
                else:
                    for g in games:
                        print_game(g, player_service, stadium_service)
        else:
            print("Невірний вибір.")


def search_menu(player_service: PlayerService,
                game_service: GameService,
                stadium_service: StadiumService):
    from datetime import datetime
    while True:
        print("\n--- Пошук ---")
        print("1. Пошук гравця за ім'ям/прізвищем")
        print("2. Пошук гри за датою та/або назвою суперника")
        print("3. Пошук стадіону за назвою")
        print("0. Назад")
        choice = input("Ваш вибір: ")

        if choice == "0":
            break
        elif choice == "1":
            kw = input("Ім'я/прізвище (частина): ")
            players = player_service.search_by_name(kw)
            if not players:
                print("Нічого не знайдено.")
            else:
                for p in players:
                    print_player(p)
        elif choice == "2":
            date_str = input(
                "Дата (ДД.ММ.РРРР) або Enter, щоб пропустити: "
            )
            date_filter = None
            if date_str.strip():
                try:
                    date_filter = datetime.strptime(
                        date_str, "%d.%м.%Y"
                    ).date()
                except ValueError:
                    print("Невірний формат дати, пошук тільки за назвою.")
            opp = input("Назва команди-суперника (можна частину): ")
            games = game_service.search_games(
                date_=date_filter,
                opponent_keyword=opp or None
            )
            if not games:
                print("Ігор не знайдено.")
            else:
                for g in games:
                    print_game(g, player_service, stadium_service)
        elif choice == "3":
            kw = input("Назва стадіону (частина): ")
            stadiums = stadium_service.search_by_name(kw)
            if not stadiums:
                print("Нічого не знайдено.")
            else:
                for s in stadiums:
                    print_stadium(s, game_service)
        else:
            print("Невірний вибір.")


def main():
    ctx = DataContext.load(DATA_FILE)
    player_service = PlayerService(ctx)
    stadium_service = StadiumService(ctx)
    game_service = GameService(ctx)

    while True:
        print("\n=== ФУТБОЛЬНИЙ МЕНЕДЖЕР (варіант 9) ===")
        print("1. Управління гравцями")
        print("2. Управління іграми")
        print("3. Управління стадіонами")
        print("4. Пошук")
        print("0. Вихід")
        choice = input("Ваш вибір: ")

        if choice == "0":
            ctx.save(DATA_FILE)
            print("Дані збережено. До побачення!")
            break
        elif choice == "1":
            manage_players(player_service, ctx)
        elif choice == "2":
            manage_games(
                game_service, player_service, stadium_service, ctx
            )
        elif choice == "3":
            manage_stadiums(stadium_service, game_service, ctx)
        elif choice == "4":
            search_menu(player_service, game_service, stadium_service)
        else:
            print("Невірний вибір.")


if __name__ == "__main__":
    main()
