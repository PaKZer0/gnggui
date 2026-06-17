from enum import Enum
from .core import Core


class CombatPhase(Enum):
    WAITING = "waiting"
    DECLARED = "declared"
    RESOLVED = "resolved"


class Combatant:
    def __init__(self, player_id, nombre, hp, fuerza, agilidad, combate, magia,
                 team, is_pj=False):
        self.player_id = player_id
        self.nombre = nombre
        self.hp = hp
        self.fuerza = fuerza
        self.agilidad = agilidad
        self.combate = combate
        self.magia = magia
        self.team = team
        self.is_pj = is_pj

        self.initiative_roll = 0
        self.initiative_dice = 0
        self.skip_next_turn = False
        self.ballesta_cargada = True
        self.has_acted = False
        self.hp_at_start = hp

        self.attack_weapons = []
        self.defense_bonus = 0
        self.agilidad_bonus = 0
        self.magia_bonus = 0

    def stats_str(self):
        return f"{self.nombre}: HP {self.hp} | ATQ {self.combate} | DEF {self.combate + self.defense_bonus}"


class CombatManager:
    def __init__(self):
        self.combatants = []
        self.turn_order = []
        self.current_turn_index = 0
        self.round = 0
        self.phase = CombatPhase.WAITING
        self.pending_attack = None
        self.log_entries = []
        self.active = False
        self.core = Core()

    def add_combatant(self, combatant_data):
        c = Combatant(**combatant_data)
        self.combatants.append(c)
        return c

    def remove_combatant(self, player_id):
        self.combatants = [c for c in self.combatants
                           if c.player_id != player_id]
        self.turn_order = [c for c in self.turn_order
                           if c.player_id != player_id]

    def change_team(self, player_id, new_team):
        c = self._get_combatant(player_id)
        if c:
            c.team = new_team

    def roll_initiative(self, magic=False):
        for c in self.combatants:
            if c.hp <= 0:
                c.initiative_roll = -1
                continue

            agil_total = c.agilidad + c.agilidad_bonus
            d = self.core.dado()
            c.initiative_dice = d
            if magic:
                c.initiative_roll = agil_total + c.magia + \
                    c.magia_bonus + d
            else:
                c.initiative_roll = agil_total + d

        self.turn_order = sorted(
            [c for c in self.combatants if c.initiative_roll > 0],
            key=lambda x: (-x.initiative_roll, x.nombre),
        )
        self.current_turn_index = 0
        self.round = 1
        self.active = True
        self.phase = CombatPhase.WAITING

        # Log initiative results
        for i, c in enumerate(self.turn_order):
            self.log_entries.append(
                f"Iniciativa: {i + 1}. {c.nombre} "
                f"(Agil {c.agilidad + c.agilidad_bonus}"
                f" + 🎲{c.initiative_dice}"
                f" = {c.initiative_roll})")

    def get_current_combatant(self):
        if not self.turn_order or self.current_turn_index >= len(
                self.turn_order):
            return None
        return self.turn_order[self.current_turn_index]

    def declare_attack(self, attacker_id, defender_id, weapon=None,
                       magic=False, distance=False, bonus_atk=0,
                       bonus_def=0):
        attacker = self._get_combatant(attacker_id)
        defender = self._get_combatant(defender_id)
        if not attacker or not defender:
            return None

        # Auto-set distance if weapon is a bow/crossbow
        if weapon:
            if weapon.get('es_arco') or weapon.get('es_ballesta'):
                distance = True

        self.pending_attack = {
            'attacker_id': attacker_id,
            'defender_id': defender_id,
            'weapon': weapon,
            'magic': magic,
            'distance': distance,
            'bonus_atk': bonus_atk,
            'bonus_def': bonus_def,
            'attacker_nombre': attacker.nombre,
            'defender_nombre': defender.nombre,
        }
        self.phase = CombatPhase.DECLARED

        return {
            'attacker': {
                'nombre': attacker.nombre,
                'hp': attacker.hp,
                'combate': attacker.combate,
                'defense_bonus': attacker.defense_bonus,
            },
            'defender': {
                'nombre': defender.nombre,
                'hp': defender.hp,
                'combate': defender.combate,
                'defense_bonus': defender.defense_bonus,
            },
            'weapon': weapon,
            'magic': magic,
            'distance': distance,
        }

    def resolve_attack(self):
        if not self.pending_attack:
            return None

        pa = self.pending_attack
        attacker = self._get_combatant(pa['attacker_id'])
        defender = self._get_combatant(pa['defender_id'])

        if not attacker or not defender:
            return None

        # Compute attack and defense values
        weapon_bonus = 0
        weapon_nombre = ''
        weapon_es_ballesta = False
        if pa['weapon']:
            weapon_bonus = pa['weapon'].get('valor', 0)
            weapon_nombre = pa['weapon'].get('nombre', '')
            weapon_es_ballesta = pa['weapon'].get('es_ballesta', False)

        if pa['magic']:
            atk_val = attacker.magia + attacker.magia_bonus
            def_val = defender.magia + defender.magia_bonus
            res, overkill = self.core.combatem_m(
                atk_val, def_val,
                pa['bonus_atk'], pa['bonus_def'],
            )
        else:
            atk_val = attacker.combate
            def_val = defender.combate + defender.defense_bonus
            res, overkill = self.core.combate(
                atk_val, def_val,
                weapon_bonus + pa['bonus_atk'], pa['bonus_def'],
            )

        # Apply damage
        if overkill:
            defender.hp = 0
        elif res > 0:
            defender.hp = max(0, defender.hp - res)
        elif res < 0:
            if not pa['distance']:
                attacker.hp = max(0, attacker.hp + res)
            else:
                pass  # ranged misses have no self-damage

        # Track ballesta state
        if weapon_es_ballesta:
            attacker.ballesta_cargada = False
            attacker.skip_next_turn = True

        # Mark attacker as acted
        attacker.has_acted = True

        # Log
        if overkill:
            msg = f"R{self.round} T{self.current_turn_index + 1}: " \
                  f"{attacker.nombre} → {defender.nombre}: " \
                  f"¡GOLPE CERTERO! ({defender.nombre} muerto)"
        elif res > 0:
            msg = f"R{self.round} T{self.current_turn_index + 1}: " \
                  f"{attacker.nombre} → {defender.nombre}: " \
                  f"{res} daño ({defender.nombre}: {defender.hp + res}→{defender.hp})"
        elif res < 0 and not pa['distance']:
            msg = f"R{self.round} T{self.current_turn_index + 1}: " \
                  f"{attacker.nombre} → {defender.nombre}: " \
                  f"ataque patético {-res} daño a sí mismo"
        elif res < 0 and pa['distance']:
            msg = f"R{self.round} T{self.current_turn_index + 1}: " \
                  f"{attacker.nombre} → {defender.nombre}: " \
                  f"disparo fallado"
        else:
            msg = f"R{self.round} T{self.current_turn_index + 1}: " \
                  f"{attacker.nombre} → {defender.nombre}: empate"

        self.log_entries.append(msg)
        self.phase = CombatPhase.RESOLVED

        return {
            'resultado': res,
            'overkill': overkill,
            'dado1': self.core.dado1,
            'dado2': self.core.dado2,
            'attacker_hp': attacker.hp,
            'defender_hp': defender.hp,
            'attacker_val': atk_val,
            'defender_val': def_val,
            'attacker_nombre': attacker.nombre,
            'defender_nombre': defender.nombre,
            'weapon_bonus': weapon_bonus,
            'weapon_nombre': weapon_nombre,
            'bonus_atk': pa['bonus_atk'],
            'bonus_def': pa['bonus_def'],
            'magic': pa['magic'],
            'distance': pa['distance'],
            'log_msg': msg,
        }

    def skip_turn(self, reason=""):
        current = self.get_current_combatant()
        if not current:
            return None

        if not current.ballesta_cargada:
            current.ballesta_cargada = True
            current.skip_next_turn = False

        current.has_acted = True

        msg = f"R{self.round} T{self.current_turn_index + 1}: " \
              f"{current.nombre} salta turno"
        if reason:
            msg += f" ({reason})"
        self.log_entries.append(msg)

        return {'skipped': current.nombre, 'reason': reason}

    def next_turn(self):
        self.phase = CombatPhase.WAITING
        self.pending_attack = None

        self.current_turn_index += 1

        # Skip dead or skip_next_turn combatants
        while self.current_turn_index < len(self.turn_order):
            c = self.turn_order[self.current_turn_index]
            if c.hp > 0:
                break
            self.current_turn_index += 1

        # Check if round is over
        if self.current_turn_index >= len(self.turn_order):
            self.round += 1
            self.current_turn_index = 0
            for c in self.combatants:
                c.has_acted = False
                if c.skip_next_turn:
                    if not c.ballesta_cargada:
                        c.ballesta_cargada = True
                        c.skip_next_turn = False

            # Skip dead at start of new round
            while self.current_turn_index < len(self.turn_order) and \
                    self.turn_order[self.current_turn_index].hp <= 0:
                self.current_turn_index += 1

        return self.get_current_combatant()

    def get_valid_targets(self, attacker_id):
        attacker = self._get_combatant(attacker_id)
        if not attacker:
            return []
        return [c for c in self.combatants
                if c.team != attacker.team and c.hp > 0]

    def get_team_combatants(self, team):
        return [c for c in self.combatants if c.team == team]

    def is_combat_over(self):
        aliados_vivos = any(
            c.hp > 0 for c in self.combatants if c.team == 'aliados')
        enemigos_vivos = any(
            c.hp > 0 for c in self.combatants if c.team == 'enemigos')
        if not aliados_vivos:
            return 'enemigos'
        if not enemigos_vivos:
            return 'aliados'
        return None

    def _get_combatant(self, player_id):
        for c in self.combatants:
            if c.player_id == player_id:
                return c
        return None
