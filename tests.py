import unittest
from datetime import date

from dal import DataContext
from services import PlayerService, StadiumService, GameService
from models import GameResult


class PlayerServiceTests(unittest.TestCase):
    """100% покриття CRUD для PlayerService."""

    def setUp(self):
        self.ctx = DataContext()
        self.svc = PlayerService(self.ctx)

    def test_add_and_get_player(self):
        p = self.svc.add_player(
            "Іван", "Іванов", date(2000, 1, 1),
            "основа", "здоровий", 1000.0
        )
        self.assertEqual(p, self.svc.get_player(p.id))

    def test_update_player_all_fields(self):
        p = self.svc.add_player(
            "Іван", "Іванов", date(2000, 1, 1),
            "основа", "здоровий", 1000.0
        )
        ok = self.svc.update_player(
            p.id,
            first_name="Петро",
            last_name="Петров",
            birth_date=date(1999, 5, 5),
            status="запас",
            health_status="травмований",
            salary=1500.0,
        )
        self.assertTrue(ok)
        upd = self.svc.get_player(p.id)
        self.assertEqual(upd.first_name, "Петро")
        self.assertEqual(upd.last_name, "Петров")
        self.assertEqual(upd.birth_date, date(1999, 5, 5))
        self.assertEqual(upd.status, "запас")
        self.assertEqual(upd.health_status, "травмований")
        self.assertEqual(upd.salary, 1500.0)

    def test_remove_player(self):
        p = self.svc.add_player(
            "Іван", "Іванов", date(2000, 1, 1),
            "основа", "здоровий", 1000.0
        )
        ok = self.svc.remove_player(p.id)
        self.assertTrue(ok)
        self.assertIsNone(self.svc.get_player(p.id))

    def test_search_by_name(self):
        self.svc.add_player(
            "Іван", "Петренко", date(2000, 1, 1),
            "основа", "здоровий", 1000.0
        )
        self.svc.add_player(
            "Петро", "Іванов", date(2000, 1, 1),
            "основа", "здоровий", 1000.0
        )
        res = self.svc.search_by_name("Іва")
        self.assertEqual(2, len(res))


class GameServiceTests(unittest.TestCase):
    """Часткове покриття GameService (мінімум 50%)."""

    def setUp(self):
        self.ctx = DataContext()
        self.player_svc = PlayerService(self.ctx)
        self.stadium_svc = StadiumService(self.ctx)
        self.game_svc = GameService(self.ctx)

        self.player = self.player_svc.add_player(
            "Іван", "Іванов", date(2000, 1, 1),
            "основа", "здоровий", 1000.0
        )
        self.stadium = self.stadium_svc.add_stadium(
            "Олімпійський", 50000, 200.0
        )

    def test_add_and_get_game(self):
        g = self.game_svc.add_game(
            date(2025, 5, 1), "Динамо", self.stadium.id
        )
        self.assertEqual(g, self.game_svc.get_game(g.id))

    def test_add_and_remove_player_from_game(self):
        g = self.game_svc.add_game(
            date(2025, 5, 1), "Динамо", self.stadium.id
        )
        self.assertTrue(
            self.game_svc.add_player_to_game(g.id, self.player.id)
        )
        self.assertIn(self.player.id,
                      self.game_svc.get_game(g.id).player_ids)
        self.assertTrue(
            self.game_svc.remove_player_from_game(g.id, self.player.id)
        )
        self.assertNotIn(
            self.player.id, self.game_svc.get_game(g.id).player_ids
        )

    def test_update_game_fields(self):
        g = self.game_svc.add_game(
            date(2025, 5, 1), "Динамо", self.stadium.id
        )
        new_date = date(2025, 6, 1)
        self.game_svc.update_game(
            g.id,
            date_=new_date,
            spectators=10000,
            result=GameResult.WON,
            opponent="Шахтар",
        )
        upd = self.game_svc.get_game(g.id)
        self.assertEqual(upd.date, new_date)
        self.assertEqual(upd.spectators, 10000)
        self.assertEqual(upd.result, GameResult.WON)
        self.assertEqual(upd.opponent, "Шахтар")

    def test_group_and_sort(self):
        g1 = self.game_svc.add_game(
            date(2025, 5, 1), "Динамо", self.stadium.id
        )
        g2 = self.game_svc.add_game(
            date(2025, 4, 1), "Шахтар", self.stadium.id
        )
        self.game_svc.update_game(g1.id, result=GameResult.WON)
        self.game_svc.update_game(g2.id, result=GameResult.LOST)

        sorted_games = self.game_svc.sort_by_date()
        self.assertEqual([g2.id, g1.id],
                         [g.id for g in sorted_games])

        grouped = self.game_svc.group_by_result()
        self.assertIn(g1, grouped[GameResult.WON])
        self.assertIn(g2, grouped[GameResult.LOST])


if __name__ == "__main__":
    unittest.main()
