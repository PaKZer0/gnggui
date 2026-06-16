import logging
from core.controller import Controller

logger = logging.getLogger(__name__)

class AbstractGui():
    instance = None

    def __init__(self, test=False, db_instance=None):
        self.con = Controller(test=test, db_instance=db_instance)
        self.is_test = test

    @classmethod
    def get_instance(cls, test=False, db_instance=None):
        if not AbstractGui.instance:
            AbstractGui.instance = cls(
                test=test, db_instance=db_instance)

        return AbstractGui.instance

    @classmethod
    def reset_instance(cls):
        AbstractGui.instance = None

    @classmethod
    def get_controller(cls):
        return cls.get_instance().con

    def purge_all_data(self):
        self.con.drop_db()

    def exit(self):
        self.con.close_db()

    def run(self):
        '''
        To be implemented by subclasses
        '''
        pass

    def build_native(self):
        '''
        To be implemented by subclasses
        '''
        pass

    def build_fmt_option_list(self, abstract_list, id_attr, fmt_func,
        option_name, with_empty=False, self_iters=None):
        '''
        To be implemented by subclasses
        '''
        pass

    def load_combo(self, option_list, id_combo):
        '''
        To be implemented by subclasses
        '''
        pass

    def load_partidas_combo(self):
        partidas = self.con.get_partidas()
        partidas_list = self.build_fmt_option_list(
            partidas, 'id', lambda x: x.nombre, 'partida')
        self.load_combo(partidas_list, 'combo-partida')

    def load_mods_equipo_combo(self):
        mods = self.con.get_mods()
        mods_list = self.build_fmt_option_list(
            mods, 'id', lambda x: x.nombre, 'mod', True, 'eqmod_iters')
        self.load_combo(mods_list, 'combo-equipo-mod')

    def load_mods_tirada_combo(self):
        mods = self.con.get_mods()
        mods_list = self.build_fmt_option_list(
            mods, 'id', lambda x: x.nombre, 'mod')
        self.load_combo(mods_list, 'combo-mod-tirada')

    def load_mods_combo(self):
        self.load_mods_equipo_combo()
        self.load_mods_tirada_combo()

    def load_razas_combo(self):
        razas = self.con.get_razas()
        razas_list = self.build_fmt_option_list(
            razas, 'id', lambda x: x.nombre, 'raza', False, 'pjraza_iters')
        self.load_combo(razas_list, 'combo-personaje-raza')

    def load_equipos_combo_gen(self, id_combo):
        def fmt_func(item):
            texto_mod = ''
            if item.mod:
                if item.valor > 0:
                    texto_mod = f' +{item.valor} en {item.mod.nombre}'
                elif item.valor < 0:
                    texto_mod = f' {item.valor} en {item.mod.nombre}'

            return f'{item.nombre}{texto_mod}'

        equipos = self.con.get_equipos()
        equipos_list = self.build_fmt_option_list(
            equipos, 'id', fmt_func, 'equipo', True, 'pjequi_iters')
        self.load_combo(equipos_list, id_combo)

    def load_equipos_pj_combo(self):
        self.load_equipos_combo_gen('combo-personaje-equipo')

    def load_equipos_asociado_combo(self):
        self.load_equipos_combo_gen('combo-equipo-asociado')

    def load_equipos_combo(self):
        self.load_equipos_pj_combo()
        self.load_equipos_asociado_combo()

    def load_dificultades_combo(self):
        def fmt_func(item):
            return f'{item.texto} ({item.valor})'

        dificultades = self.con.get_dificultades()
        dificultades_list = self.build_fmt_option_list(
            dificultades, 'id', fmt_func, 'dificultad')
        self.load_combo(dificultades_list, 'combo-dificultad-tirada')

    def load_personajes_combo(self, id_combo):
        def fmt_func(item):
            return item.combo_str()

        personajes = self.con.get_personajes(self.partida.id)
        personajes_list = self.build_fmt_option_list(
            personajes, 'id', fmt_func, 'personaje', False, 'pj_iters')
        self.load_combo(personajes_list, id_combo)

    def load_personajes_combos(self):
        self.load_personajes_combo('combo-pj-tirada')
        self.load_personajes_combo('combo-pnj-tirada')
        self.load_personajes_combo('combo-pj-combate')
        self.load_personajes_combo('combo-pnj-combate')

        self.id_pj_ini = None
        self.id_pnj_ini = None

    def load_personajes_disponibles_combos(self):
        def fmt_func(item):
            return item.combo_str()

        logger.debug('Cargando personajes disponibles para {}'.format(self.partida.id))
        personajes = self.con.get_personajes_disponibles(self.partida.id)
        personajes_list = self.build_fmt_option_list(
            personajes, 'id', fmt_func, 'personaje', False, 'pj_iters')
        self.load_combo(personajes_list, 'combo-personaje-importar')

    def load_spiners(self):
        skill_spinners = self.get_skill_spinners()
        hp_spinners = self.get_hp_spinners()
        other_spinners = self.get_other_spinners()

        all_spinners = skill_spinners + hp_spinners + other_spinners

        self.init_all_spinners(all_spinners)
        self.init_skill_spinners(skill_spinners)
        self.init_hp_spinners(hp_spinners)

    def build(self):
        '''
        Builds the basic gui
        '''
        # build specific gui code
        self.build_native()

        # cargar combos
        self.load_partidas_combo()
        self.load_mods_combo()
        self.load_razas_combo()
        self.load_equipos_combo()
        self.load_dificultades_combo()

        # load spinners
        self.load_spiners()

        # cargar lista equipo
        self.load_list_equipo()

        # set vars
        self.partida             = None
        self.id_personaje_sel    = None
        self.id_pj_ini           = None
        self.id_pnj_ini          = None
        self.id_pj_ataca         = None
        self.id_pj_defiende      = None
        self.ataca_pj            = None
        self.bt_asignar_activado = False
        self.bt_reset_activado   = False
        self.check_magia_ini     = False
        self.check_magia_com     = False
