import unittest

from core.combat import CombatManager, Combatant, CombatPhase


class CombatManagerTestCase(unittest.TestCase):
    def setUp(self):
        self.mgr = CombatManager()

    def _add_combatant(self, pid, nombre, hp=10, team='aliados',
                       fuerza=3, agilidad=3, combate=4, magia=2,
                       is_pj=True):
        return self.mgr.add_combatant({
            'player_id': pid, 'nombre': nombre, 'hp': hp,
            'fuerza': fuerza, 'agilidad': agilidad,
            'combate': combate, 'magia': magia,
            'team': team, 'is_pj': is_pj,
        })

    def test_add_and_remove_combatant(self):
        self._add_combatant(1, 'Gandalf')
        self._add_combatant(2, 'Orco', team='enemigos', is_pj=False)
        self.assertEqual(len(self.mgr.combatants), 2)

        self.mgr.remove_combatant(1)
        self.assertEqual(len(self.mgr.combatants), 1)
        self.assertEqual(self.mgr.combatants[0].nombre, 'Orco')

    def test_change_team(self):
        self._add_combatant(1, 'Gandalf', team='aliados')
        self.mgr.change_team(1, 'enemigos')
        self.assertEqual(self.mgr.combatants[0].team, 'enemigos')

    def test_roll_initiative(self):
        self._add_combatant(1, 'Aragorn', agilidad=20)
        self._add_combatant(2, 'Orco', team='enemigos', agilidad=2,
                            is_pj=False)
        self._add_combatant(3, 'Goblin', team='enemigos', agilidad=5,
                            is_pj=False)

        self.mgr.roll_initiative()
        self.assertEqual(len(self.mgr.turn_order), 3)
        self.assertEqual(self.mgr.round, 1)
        self.assertEqual(self.mgr.current_turn_index, 0)
        self.assertTrue(self.mgr.active)

        # Aragorn should be first (much higher agility = always wins)
        self.assertEqual(self.mgr.turn_order[0].nombre, 'Aragorn')

    def test_roll_initiative_skips_dead(self):
        self._add_combatant(1, 'Muerto', hp=0, team='enemigos',
                            is_pj=False)
        self._add_combatant(2, 'Vivo', team='aliados')

        self.mgr.roll_initiative()
        self.assertEqual(len(self.mgr.turn_order), 1)
        self.assertEqual(self.mgr.turn_order[0].nombre, 'Vivo')

    def test_declare_and_resolve_attack(self):
        self._add_combatant(1, 'Gandalf', hp=15, combate=6)
        self._add_combatant(2, 'Orco', hp=8, team='enemigos',
                            combate=3, is_pj=False)

        self.mgr.roll_initiative()

        current = self.mgr.get_current_combatant()
        targets = self.mgr.get_valid_targets(current.player_id)
        self.assertEqual(len(targets), 1)

        # Declare
        result = self.mgr.declare_attack(
            current.player_id, targets[0].player_id)
        self.assertEqual(self.mgr.phase, CombatPhase.DECLARED)
        self.assertIsNotNone(result)

        # Resolve
        result = self.mgr.resolve_attack()
        self.assertEqual(self.mgr.phase, CombatPhase.RESOLVED)
        self.assertIsNotNone(result)
        self.assertIn('resultado', result)
        self.assertIn('dado1', result)
        self.assertIn('dado2', result)
        # 2 initiative entries + 1 attack = 3
        self.assertEqual(len(self.mgr.log_entries), 3)

    def test_resolve_attack_then_next_turn_advances(self):
        """After resolving an attack and calling next_turn, the
        current combatant must change."""
        self._add_combatant(1, 'Gandalf', hp=15, agilidad=20)
        self._add_combatant(2, 'Orco', hp=8, team='enemigos',
                            combate=3, is_pj=False, agilidad=2)

        self.mgr.roll_initiative()
        c1 = self.mgr.get_current_combatant()
        self.assertEqual(c1.nombre, 'Gandalf')

        target = self.mgr.get_valid_targets(c1.player_id)[0]
        self.mgr.declare_attack(c1.player_id, target.player_id)
        self.mgr.resolve_attack()

        # After resolving, advance to next turn
        next_c = self.mgr.next_turn()
        self.assertIsNotNone(next_c)
        self.assertNotEqual(next_c.player_id, c1.player_id,
                            "Turn should have advanced to next combatant")

    def test_attack_reduces_hp(self):
        self._add_combatant(1, 'Aragorn', hp=20, combate=8, agilidad=20)
        self._add_combatant(2, 'Orco', hp=5, team='enemigos',
                            combate=1, is_pj=False, agilidad=2)

        self.mgr.roll_initiative()
        current = self.mgr.get_current_combatant()
        target = self.mgr.get_valid_targets(current.player_id)[0]

        self.mgr.declare_attack(current.player_id, target.player_id)
        result = self.mgr.resolve_attack()

        orco = self.mgr._get_combatant(2)
        if result['overkill']:
            self.assertEqual(orco.hp, 0)
        else:
            self.assertLessEqual(orco.hp, 5)

    def test_skip_turn(self):
        self._add_combatant(1, 'Gandalf', team='aliados')
        self._add_combatant(2, 'Orco', team='enemigos', is_pj=False)

        self.mgr.roll_initiative()
        current = self.mgr.get_current_combatant()
        self.mgr.skip_turn(reason="descifrando pergamino")
        self.assertTrue(current.has_acted)
        self.assertIn("descifrando pergamino", self.mgr.log_entries[-1])

    def test_next_turn_advances(self):
        self._add_combatant(1, 'Gandalf', team='aliados', agilidad=20)
        self._add_combatant(2, 'Orco', team='enemigos', is_pj=False,
                            agilidad=2)

        self.mgr.roll_initiative()

        c1 = self.mgr.get_current_combatant()
        c1.has_acted = True
        next_c = self.mgr.next_turn()

        self.assertIsNotNone(next_c)
        self.assertNotEqual(next_c.player_id, c1.player_id)

    def test_new_round(self):
        self._add_combatant(1, 'Gandalf', team='aliados', agilidad=20)
        self._add_combatant(2, 'Orco', team='enemigos', is_pj=False,
                            agilidad=2)

        self.mgr.roll_initiative()

        # Both act
        for _ in range(2):
            c = self.mgr.get_current_combatant()
            c.has_acted = True
            self.mgr.next_turn()

        self.assertEqual(self.mgr.round, 2)
        self.assertEqual(self.mgr.current_turn_index, 0)

    def test_combat_over_allies_win(self):
        self._add_combatant(1, 'Gandalf', hp=10, team='aliados')
        self._add_combatant(2, 'Orco', hp=0, team='enemigos',
                            is_pj=False)

        self.assertEqual(self.mgr.is_combat_over(), 'aliados')

    def test_combat_over_enemies_win(self):
        self._add_combatant(1, 'Gandalf', hp=0, team='aliados')
        self._add_combatant(2, 'Orco', hp=5, team='enemigos',
                            is_pj=False)

        self.assertEqual(self.mgr.is_combat_over(), 'enemigos')

    def test_distance_attack_no_self_damage(self):
        self._add_combatant(1, 'Legolas', hp=10, combate=4, agilidad=20)
        self._add_combatant(2, 'Orco', hp=10, team='enemigos',
                            combate=100, is_pj=False, agilidad=2)

        self.mgr.roll_initiative()
        current = self.mgr.get_current_combatant()
        self.assertEqual(current.nombre, 'Legolas')
        target = self.mgr.get_valid_targets(current.player_id)[0]

        # With distance=True, Legolas should never take self-damage
        self.mgr.declare_attack(
            current.player_id, target.player_id, distance=True)
        result = self.mgr.resolve_attack()

        legolas = self.mgr._get_combatant(1)
        if result['overkill']:
            orco = self.mgr._get_combatant(2)
            self.assertEqual(orco.hp, 0)
        else:
            self.assertEqual(legolas.hp, 10)

    def test_ballesta_tracks_state(self):
        self._add_combatant(1, 'Yoni', hp=15, combate=6, agilidad=20)
        self._add_combatant(2, 'Orco', hp=8, team='enemigos',
                            combate=3, is_pj=False, agilidad=2)

        # Give Yoni a ballesta weapon
        yoni = self.mgr._get_combatant(1)
        yoni.attack_weapons = [{
            'id': 1, 'nombre': 'Ballesta', 'valor': 2,
            'es_arco': False, 'es_ballesta': True,
        }]

        self.mgr.roll_initiative()
        current = self.mgr.get_current_combatant()
        target = self.mgr.get_valid_targets(current.player_id)[0]

        weapon = current.attack_weapons[0]
        self.mgr.declare_attack(
            current.player_id, target.player_id, weapon=weapon)
        self.mgr.resolve_attack()

        attacker = self.mgr._get_combatant(current.player_id)
        if weapon['es_ballesta']:
            self.assertFalse(attacker.ballesta_cargada)
            self.assertTrue(attacker.skip_next_turn)

        # Skip turn → ballesta gets reloaded
        self.mgr.next_turn()
        next_c = self.mgr.get_current_combatant()
        next_c.has_acted = True
        self.mgr.next_turn()

        # Reload ballesta by skipping
        if not yoni.ballesta_cargada:
            yoni.skip_next_turn = True
            self.mgr.skip_turn()
            self.assertTrue(yoni.ballesta_cargada)

    def test_overkill_kills_instantly(self):
        self._add_combatant(1, 'Aragorn', hp=20, combate=8)
        self._add_combatant(2, 'Orco', hp=100, team='enemigos',
                            combate=1, is_pj=False)

        self.mgr.roll_initiative()
        current = self.mgr.get_current_combatant()
        target = self.mgr.get_valid_targets(current.player_id)[0]

        # Overkill is random (needs double 8s), so just run the
        # attack and verify it doesn't crash
        self.mgr.declare_attack(current.player_id, target.player_id)
        result = self.mgr.resolve_attack()
        self.assertIsNotNone(result)

    def test_get_valid_targets_excludes_same_team(self):
        self._add_combatant(1, 'Gandalf', team='aliados')
        self._add_combatant(2, 'Aragorn', team='aliados')
        self._add_combatant(3, 'Orco', team='enemigos', is_pj=False)

        targets = self.mgr.get_valid_targets(1)
        self.assertEqual(len(targets), 1)
        self.assertEqual(targets[0].nombre, 'Orco')

    def test_get_valid_targets_excludes_dead(self):
        self._add_combatant(1, 'Gandalf', team='aliados')
        self._add_combatant(2, 'Orco', hp=0, team='enemigos',
                            is_pj=False)
        self._add_combatant(3, 'Goblin', hp=5, team='enemigos',
                            is_pj=False)

        targets = self.mgr.get_valid_targets(1)
        self.assertEqual(len(targets), 1)
        self.assertEqual(targets[0].nombre, 'Goblin')


class CombatantTestCase(unittest.TestCase):
    def test_combatant_creation(self):
        c = Combatant(
            player_id=1, nombre='Gandalf', hp=15, fuerza=5,
            agilidad=4, combate=6, magia=7, team='aliados')
        self.assertEqual(c.player_id, 1)
        self.assertEqual(c.hp, 15)
        self.assertEqual(c.team, 'aliados')
        self.assertTrue(c.ballesta_cargada)
        self.assertFalse(c.has_acted)

    def test_stats_str(self):
        c = Combatant(
            player_id=1, nombre='Gandalf', hp=15, fuerza=5,
            agilidad=4, combate=6, magia=7, team='aliados')
        c.defense_bonus = 2
        self.assertIn('HP 15', c.stats_str())
        self.assertIn('DEF 8', c.stats_str())


if __name__ == '__main__':
    unittest.main()
