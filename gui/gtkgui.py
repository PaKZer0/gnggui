import os
import gi
gi.require_version('Gtk', '3.0')
from gi.repository import Gtk
import logging
from pprint import pprint
from collections import OrderedDict

from core.controller import Controller
from core.combat import CombatPhase
from gui.abstractgui import AbstractGui

logger = logging.getLogger(__name__)

#logging.basicConfig(filename='output.log',level=logging.DEBUG)

def get_utils():
    gui = GnGGladeGui.get_instance()
    con = gui.get_controller()

    return gui, con

class GnGGladeGui(AbstractGui):
    text_tirada_sinopo = "Sin oposición"
    text_tirada_conopo = "Con oposición"

    _buttons_equipos = {}
    _buttons_personajes = {}

    _stats_pjs = OrderedDict()
    _stats_label_attrs = None

    def get_skill_spinners(self):
        pj_fuerza = self.get_object("spinner-personaje-fuerza")
        pj_agilidad = self.get_object("spinner-personaje-agilidad")
        pj_inteligencia = self.get_object("spinner-personaje-inteligencia")
        pj_carisma = self.get_object("spinner-personaje-carisma")
        pj_combate = self.get_object("spinner-personaje-combate")
        pj_conocimientos = self.get_object("spinner-personaje-conocimientos")
        pj_latrocinio = self.get_object("spinner-personaje-latrocinio")
        pj_magia = self.get_object("spinner-personaje-magia")
        pj_sociales = self.get_object("spinner-personaje-sociales")

        return [pj_fuerza, pj_agilidad, pj_inteligencia,
                    pj_carisma, pj_combate, pj_conocimientos, 
                    pj_latrocinio, pj_magia, pj_sociales]

    def get_hp_spinners(self):
        pj_hp = self.get_object("spinner-personaje-hp")
        hppj_combate = self.get_object("spin-hppj-combate")
        hppnj_combate = self.get_object("spin-hppnj-combate")

        return [pj_hp, hppj_combate, hppnj_combate]

    def get_other_spinners(self):
        equipo_valor = self.get_object("spin-equipo-valor")
        equipo_equipoasociado = self.get_object("spin-equipo-unidades")
        bonuspj_tirada = self.get_object("spinner-bonuspj-tirada")
        bonuspnj_tirada = self.get_object("spinner-bonuspnj-tirada")
        bonusinipj_combate = self.get_object("spin-bonusinipj-combate")
        bonusinipnj_combate = self.get_object("spin-bonusinipnj-combate")
        bonuscombpj_combate = self.get_object("spin-bonuscombpj-combate")
        bonuscombpnj_combate = self.get_object("spin-bonuscombpnj-combate")
        pj_multiplicar = self.get_object("spinner-personaje-multiplicar")

        return [equipo_valor, equipo_equipoasociado,
                    bonuspj_tirada, bonuspnj_tirada,
                    bonusinipj_combate, bonusinipnj_combate,
                    bonuscombpj_combate, bonuscombpnj_combate,
                    pj_multiplicar]

    def init_all_spinners(self, all_spinners):
        # set all to integer spinners
        for spiner in all_spinners:
            spiner.set_digits(0)
            spiner.set_numeric(True)

        # set adjustements
        for spiner in all_spinners:
            #value, lower, upper, step_increment, page_increment, page_size
            adjustment = dict(
                value=0,
                lower=-1000,
                upper=1000,
                step_increment=1,
                page_increment=0,
                page_size=0,
            )
            spiner.set_adjustment(Gtk.Adjustment(**adjustment))

    def init_skill_spinners(self, skill_spinners):
        for spiner in skill_spinners:
            adjustment = dict(
                value=0,
                lower=1,
                upper=8,
                step_increment=1,
                page_increment=0,
                page_size=0,
            )
            spiner.set_adjustment(Gtk.Adjustment(**adjustment))

    def init_hp_spinners(self, hp_spinners):
        for spiner in hp_spinners:
            adjustment = dict(
                value=0,
                lower=0,
                upper=1000,
                step_increment=1,
                page_increment=0,
                page_size=0,
            )
            spiner.set_adjustment(Gtk.Adjustment(**adjustment))

    def build_native(self):
        # build glade
        self.builder = Gtk.Builder()
        current_path = os.path.dirname(__file__)
        self.builder.add_from_file("{}/gngui.glade".format(current_path))

        # build new combat tab
        self.build_combat_tab()

    def bind_signals(self):
        ## window ##
        window = self.builder.get_object("window1")
        window.connect("destroy", Handler.onDestroy)
        window.connect("show", Handler.onShowMain)
        window.show_all()

        ## tab seleccionar ##
        bnewpartida = self.builder.get_object("button-new-partida")
        bnewpartida.connect("clicked", Handler.onCrearPartida)

        bloadpartida = self.builder.get_object("button-load-partida")
        bloadpartida.connect("clicked", Handler.onSeleccionarPartida)

        brmpartida = self.builder.get_object("button-remove-partida")
        brmpartida.connect("clicked", Handler.onBorrarPartida)

        bshowcombates = self.builder.get_object("button-show-combates")
        bshowcombates.connect("clicked", Handler.onShowCombates)

        bshowstats = self.builder.get_object("button-show-stats")
        bshowstats.connect("clicked", Handler.onShowStats)

        ## tab partida ##
        beditpartida = self.builder.get_object("button-edit-partida")
        beditpartida.connect("clicked", Handler.onEditPartida)

        ## tab equipo ##
        bguardarequ = self.builder.get_object("button-equipo-guardar")
        bguardarequ.connect("clicked", Handler.onGuardarEquipo)

        bnuevoequ = self.builder.get_object("button-equipo-nuevo")
        bnuevoequ.connect("clicked", Handler.onNuevoEquipo)

        ## tab personajes ##
        bguardarpj = self.builder.get_object("button-personaje-guardar")
        bguardarpj.connect("clicked", Handler.onGuardarPersonajeButton)

        bresethp = self.builder.get_object("button-personaje-resethp")
        bresethp.connect("clicked", Handler.onResetearHPPersonajeButton)

        bmultiplicarpj = self.builder.get_object("button-personaje-multiplicar")
        bmultiplicarpj.connect("clicked", Handler.onMultiplicarPersonaje)

        bimportarpj = self.builder.get_object("button-personaje-importar")
        bimportarpj.connect("clicked", Handler.onImportarPersonaje)

        ## tab tiradas ##
        seltiradapj = self.builder.get_object("combo-pj-tirada")
        seltiradapj.connect("notify::popup-shown", Handler.onChangeSelPjTirada)
        seltiradapj.connect("changed", Handler.onChangeSelPjTirada)

        seltiradamod = self.builder.get_object("combo-mod-tirada")
        seltiradamod.connect("notify::popup-shown", Handler.onChangeSelModTirada)
        seltiradamod.connect("changed", Handler.onChangeSelModTirada)

        seltiradapj = self.builder.get_object("combo-pnj-tirada")
        seltiradapj.connect("notify::popup-shown", Handler.onChangeSelPnjTirada)
        seltiradapj.connect("changed", Handler.onChangeSelPnjTirada)

        btirarso = self.builder.get_object("button-tirarso-tiradas")
        btirarso.connect("clicked", Handler.onTirarSinOposicion)

        bborrarso = self.builder.get_object("button-borrarso-tiradas")
        bborrarso.connect("clicked", Handler.onBorrarSinOposicion)

        btirarco = self.builder.get_object("button-tirarco-tiradas")
        btirarco.connect("clicked", Handler.onTirarConOposicion)

        bborrarco = self.builder.get_object("button-borrarco-tiradas")
        bborrarco.connect("clicked", Handler.onBorrarConOposicion)

        ## tab combate ##
        bresethppj1 = self.builder.get_object("button-restaurapj1-combate")
        bresethppj1.connect("clicked", Handler.onResetearPj, {'is_pj': True})

        bresethppnj = self.builder.get_object("button-restaurapnj-combate")
        bresethppnj.connect("clicked", Handler.onResetearPj, {'is_pj': False})

        btirarini = self.builder.get_object("button-tirarini-combate")
        btirarini.connect("clicked", Handler.onTirarIniciativa)

        cpjcombate = self.builder.get_object("combo-pj-combate")
        cpjcombate.connect("changed", Handler.onSeleccionarPj)
        cpjcombate.connect("notify::popup-shown", Handler.onSeleccionarPj)

        cpnjcombate = self.builder.get_object("combo-pnj-combate")
        cpnjcombate.connect("changed", Handler.onSeleccionarPnj)
        cpnjcombate.connect("notify::popup-shown", Handler.onSeleccionarPnj)

        hppj_combate = self.get_object("spin-hppj-combate")
        hppj_combate.connect("value-changed", Handler.onChangevaluePjHp)

        hppnj_combate = self.get_object("spin-hppnj-combate")
        hppnj_combate.connect("value-changed", Handler.onChangevaluePnjHp)

        self.connect_combat_buttons(False)

    def connect_combat_buttons(self, activate=True):
        callbacktirar  = Handler.voidCallback
        callbackborrar = Handler.voidCallback

        if activate:
            callbacktirar  = Handler.onTirarCombate
            callbackborrar = Handler.onBorrarCombate

        btirarcom = self.get_object("button-tirarcomb-combate")
        btirarcom.set_sensitive(activate)
        btirarcom.connect("clicked", callbacktirar)

        callbacktirar = Handler.voidCallback

        bborrarcom = self.get_object("button-borrarcomb-combate")
        bborrarcom.set_sensitive(activate)
        bborrarcom.connect("clicked", callbackborrar)

    def get_object(self, object_id):
        return self.builder.get_object(object_id)

    def exit(self):
        super().exit()
        try:
            exit()
        except SystemExit:
            pass
        except NameError:
            pass

        Gtk.main_quit()

    def build_fmt_option_list(self, abstract_list, id_attr, fmt_func, 
        option_name, with_empty=False, self_iters=None):
        ret = Gtk.ListStore(int, str)

        # iniciar iter list
        if self_iters:
            setattr(self, self_iters,  {})

        if with_empty:
            # append empty
            empty_iter = ret.append([-1, ''])

            if self_iters:
                iters = getattr(self, self_iters)
                iters[-1] = empty_iter
                setattr(self, self_iters,  iters)

        for item in abstract_list:
            id_value = getattr(item, id_attr)
            str_value = fmt_func(item)
            logger.debug(
                f'Cargando {option_name} id {id_value} nombre {str_value}')
            new_iter = ret.append([id_value, str_value])

            if self_iters:
                iters = getattr(self, self_iters)
                iters[id_value] = new_iter
                setattr(self, self_iters,  iters)

        return ret

    def load_combo(self, option_list, id_combo):
        renderer_text = Gtk.CellRendererCombo()
        combo = self.builder.get_object(id_combo)
        combo.clear()
        combo.set_model(option_list)
        combo.pack_start(renderer_text, True)
        combo.add_attribute(renderer_text, "text", 1)

    def load_partida_info(self, partida=None):
        if not partida:
            partida = self.partida

        lab_partida_nombre = self.builder.get_object("entry-partida-name")
        tx_partida_descripcion = self.builder.get_object("text-partida-descripcion")

        lab_partida_nombre.set_text(partida.nombre)
        info_buffer = Gtk.TextBuffer()
        descripcion = '' if not partida.descripcion else partida.descripcion
        info_buffer.set_text(descripcion)
        tx_partida_descripcion.set_buffer(info_buffer)

    def limpiar_form_equipo(self):
        entry_nombre = self.get_object("entry-equipo-nombre")
        combo_mod = self.get_object("combo-equipo-mod")
        spin_valor = self.get_object("spin-equipo-valor")
        equipo_descripcion = self.get_object("equipo-text-descripcion")
        spin_unidades = self.get_object("spin-equipo-unidades")
        combo_equipo_asociado = self.get_object("combo-equipo-asociado")

        entry_nombre.set_text('')
        equipo_descripcion.set_buffer(Gtk.TextBuffer())
        spin_valor.set_value(0)
        combo_mod.set_active_iter(None)
        spin_unidades.set_value(0)
        combo_equipo_asociado.set_active_iter(None)

    def load_list_equipo(self):
        self._buttons_equipos = {}
        list_equipo = self.get_object("equipos-list")
        equipos = self.con.get_equipos()

        for equipo in equipos:
            row = Gtk.ListBoxRow()
            hbox = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=50)
            hbox.set_homogeneous(True)
            row.add(hbox)

            texto_mod = ''
            if equipo.mod:
                if equipo.valor > 0:
                    texto_mod = ' +{} en {}'.format(equipo.valor, equipo.mod.nombre)
                elif equipo.valor < 0:
                    texto_mod = ' {} en {}'.format(equipo.valor, equipo.mod.nombre)

            texto_nombre = '{}{}'.format(
                equipo.nombre,
                texto_mod,
            )
            label_datos = Gtk.Label(label=texto_nombre, xalign=0)
            hbox.pack_start(label_datos, True, True, 0)

            label_descrip = Gtk.Label(label=equipo.descripcion, xalign=0)
            label_descrip.set_line_wrap(True)
            hbox.pack_start(label_descrip, True, True, 0)

            buttongrid = Gtk.Grid()

            button_editar = Gtk.Button.new_with_label("Editar")
            button_editar.connect('clicked', Handler.onEditarEquipoButton, {'id_equipo': equipo.id})
            buttongrid.add(button_editar)

            button_borrar = Gtk.Button.new_with_label("Borrar")
            button_borrar.connect('clicked', Handler.onBorrarEquipoButton, {'id_equipo': equipo.id})
            buttongrid.add(button_borrar)

            hbox.pack_start(buttongrid, True, True, 0)

            list_equipo.add(row)
            self._buttons_equipos[equipo.id] = {
                'edit': button_editar,
                'delete': button_borrar,
            }

        list_equipo.show_all()

    def refrescar_lista_equipo(self):
        logger.debug('Refrescando lista equipo')
        list_equipo = self.get_object("equipos-list")
        children = list_equipo.get_children()
        for child in children:
            list_equipo.remove(child)

        self.load_list_equipo()

    def load_list_personajes(self):
        list_personaje = self.get_object("list-personajes")
        # limpiar
        children = list_personaje.get_children()
        for child in children:
            list_personaje.remove(child)

        self._buttons_personajes = {}

        if self.partida:
            personajes = self.con.get_personajes(self.partida.id)

            for personaje in personajes:
                row = Gtk.ListBoxRow()
                hbox = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=5)
                hbox.set_homogeneous(True)
                row.add(hbox)

                txt_nombre = personaje.combo_str()
                check_mostrar = Gtk.CheckButton(label=txt_nombre, xalign=0)
                check_mostrar.set_active(False)

                if personaje.id in self._stats_pjs:
                    check_mostrar.set_active(True)

                check_mostrar.connect("clicked", Handler.onDisplayPjStat,
                    {'id_personaje': personaje.id})
                hbox.pack_start(check_mostrar, True, True, 0)

                txt_stats = personaje.listapj_stats()
                label_stats = Gtk.Label(label=txt_stats, xalign=0)
                hbox.pack_start(label_stats, True, True, 0)

                buttongrid = Gtk.Grid()

                button_editar = Gtk.Button.new_with_label("Editar")
                button_editar.connect('clicked', Handler.onEditarPersonajeButton, {'id_personaje': personaje.id})
                buttongrid.add(button_editar)

                button_borrar = Gtk.Button.new_with_label("Borrar")
                button_borrar.connect('clicked', Handler.onBorrarPersonajeButton, {'id_personaje': personaje.id})
                buttongrid.add(button_borrar)

                button_multiplicar = Gtk.Button.new_with_label("Multiplicar")
                button_multiplicar.connect('clicked', Handler.onMultiplicarPersonaje, {'id_personaje': personaje.id})
                buttongrid.add(button_multiplicar)

                button_clonar = Gtk.Button.new_with_label("Clonar")
                button_clonar.connect('clicked', Handler.onClonarPersonaje, {'id_personaje': personaje.id})
                buttongrid.add(button_clonar)

                button_quitar = Gtk.Button.new_with_label("Quitar")
                if self.con.puede_quitar_pj_partida(personaje.id):
                    button_quitar.set_sensitive(True)
                    button_quitar.connect('clicked', Handler.onQuitarPersonaje, {'id_personaje': personaje.id})
                else:
                    button_quitar.set_sensitive(False)

                buttongrid.add(button_quitar)

                hbox.pack_start(buttongrid, True, True, 0)

                list_personaje.add(row)
                self._buttons_personajes[personaje.id] = {
                    'edit': button_editar,
                    'delete': button_borrar,
                    'multi': button_multiplicar,
                    'clone': button_clonar,
                    'quitar': button_quitar,
                    'stats': check_mostrar,
                }

        list_personaje.show_all()
        self.refrescar_pantalla_stats()

    def refrescar_lista_personajes(self):
        logger.debug('Refrescando lista personajes')
        list_personajes = self.get_object("list-personajes")

        self.load_list_personajes()
        self.refrescar_pantalla_stats()
        self.load_combat_list()

    def reiniciar_pjdict_stats(self):
        self._stats_pjs = OrderedDict()

    def refrescar_pantalla_stats(self):
        listas_personajes = [
            self.get_object("stats-list-pjs"),
            self.get_object("stats-list-pnjs"),
        ]

        pjs_dict = self._stats_pjs

        # pintar en pantalla
        # limpiar
        children = listas_personajes[0].get_children()
        for child in children:
            listas_personajes[0].remove(child)

        children = listas_personajes[1].get_children()
        for child in children:
            listas_personajes[1].remove(child)

        # mostrar
        for pj_id, pj_dict in pjs_dict.items():
            row = pj_dict['row']
            personaje = self.con.get_personaje(pj_id)

            if personaje.is_pj:
                list_personaje = listas_personajes[0]
            else:
                list_personaje = listas_personajes[1]

            list_personaje.add(row)

        listas_personajes[0].show_all()
        listas_personajes[1].show_all()

    def load_list_equipos_pj(self):
        self.refrescar_lista_equipos_pj(True)
        list_equipo = self.get_object("list-personaje-equipo")

        if self.id_personaje_sel:
            equipos = self.con.get_equipos_personaje(self.id_personaje_sel)

            for equipo in equipos:
                row = Gtk.ListBoxRow()
                hbox = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=50)
                row.add(hbox)

                texto_mod = ''
                if equipo.mod:
                    if equipo.valor > 0:
                        texto_mod = ' +{} en {}'.format(equipo.valor, equipo.mod.nombre)
                    elif equipo.valor < 0:
                        texto_mod = ' {} en {}'.format(equipo.valor, equipo.mod.nombre)

                texto_nombre = '{}{}'.format(
                    equipo.nombre,
                    texto_mod,
                )
                label_datos = Gtk.Label(texto_nombre, xalign=0)
                hbox.pack_start(label_datos, True, True, 0)

                label_descrip = Gtk.Label(equipo.descripcion, xalign=0)
                hbox.pack_start(label_descrip, True, True, 0)

                button_borrar = Gtk.Button.new_with_label("Borrar")
                button_borrar.connect('clicked', Handler.onBorrarEquipoPjButton, {'id_pj_equipo': equipo.id_pj_equipo})
                hbox.pack_start(button_borrar, True, True, 0)

                list_equipo.add(row)

            list_equipo.show_all()

    def refrescar_lista_equipos_pj(self, delete=False):
        logger.debug('Refrescando lista equipos asignados. delete: {}'.format(delete))
        list_equipo = self.get_object("list-personaje-equipo")
        children = list_equipo.get_children()
        for child in children:
            list_equipo.remove(child)

        if not delete:
            self.load_list_equipos_pj()

    def limpiar_form_personaje(self):
        entry_nombre = self.get_object("entry-personaje-nombre")
        entry_profesion = self.get_object("entry-personaje-profesion")
        combo_raza = self.get_object("combo-personaje-raza")
        entry_pueblo = self.get_object("entry-personaje-pueblo")
        spinner_hp = self.get_object("spinner-personaje-hp")
        spinner_fuerza = self.get_object("spinner-personaje-fuerza")
        spinner_agilidad = self.get_object("spinner-personaje-agilidad")
        spinner_inteligencia = self.get_object("spinner-personaje-inteligencia")
        spinner_carisma = self.get_object("spinner-personaje-carisma")
        spinner_combate = self.get_object("spinner-personaje-combate")
        spinner_conocimientos = self.get_object("spinner-personaje-conocimientos")
        spinner_latrocinio = self.get_object("spinner-personaje-latrocinio")
        spinner_magia = self.get_object("spinner-personaje-magia")
        spinner_sociales = self.get_object("spinner-personaje-sociales")
        check_ispj = self.get_object("check-personaje-ispj")
        text_notas = self.get_object("text-personaje-notas")
        button_asignar = self.get_object("button-personaje-equipo")
        button_resetear = self.get_object("button-personaje-resetform")
        label_ataque = self.get_object("label-personaje-ataque")
        label_defensa = self.get_object("label-personaje-defensa")

        entry_nombre.set_text('')
        entry_profesion.set_text('')
        entry_pueblo.set_text('')
        text_notas.set_buffer(Gtk.TextBuffer())
        spinner_hp.set_value(1)
        spinner_fuerza.set_value(1)
        spinner_agilidad.set_value(1)
        spinner_inteligencia.set_value(1)
        spinner_carisma.set_value(1)
        spinner_combate.set_value(1)
        spinner_conocimientos.set_value(1)
        spinner_latrocinio.set_value(1)
        spinner_magia.set_value(1)
        spinner_sociales.set_value(1)
        combo_raza.set_active_iter(None)
        label_ataque.set_text('_')
        label_defensa.set_text('_')
        check_ispj.set_active(False)

        button_asignar.set_sensitive(False)
        button_asignar.connect("clicked", Handler.voidCallback)
        button_resetear.set_sensitive(False)
        button_resetear.connect("clicked", Handler.voidCallback)

        self.bt_asignar_activado = False
        self.bt_reset_activado = False
        self.refrescar_lista_equipos_pj(True)

    def tabs_start(self, sensitive):
        tab1 = self.builder.get_object("tab-partida")
        tab1.set_sensitive(sensitive)
        tab3 = self.builder.get_object("tab-personaje")
        tab3.set_sensitive(sensitive)
        tab4 = self.builder.get_object("tab-tiradas")
        tab4.set_sensitive(sensitive)
        self.tab_combate_label.set_sensitive(sensitive)

    def run(self):
        super().run()
        self.build()
        self.bind_signals()

        if not self.is_test:
            Gtk.main()

        return self

    def build_combat_tab(self):
        notebook = self.get_object("notebook")

        self.combat_main_box = Gtk.Box(
            orientation=Gtk.Orientation.VERTICAL, spacing=5)
        self.combat_main_box.set_margin_start(5)
        self.combat_main_box.set_margin_end(5)
        self.combat_main_box.set_margin_top(5)

        # --- Top bar ---
        top_bar = Gtk.Box(
            orientation=Gtk.Orientation.HORIZONTAL, spacing=5)
        self.bt_iniciar_combate = Gtk.Button(label="Iniciar Combate")
        self.bt_iniciar_combate.connect(
            "clicked", Handler.onIniciarCombate)
        self.bt_saltar_turno = Gtk.Button(label="Saltar Turno")
        self.bt_saltar_turno.connect(
            "clicked", Handler.onSaltarTurno)
        self.bt_siguiente_turno = Gtk.Button(label="Siguiente")
        self.bt_siguiente_turno.connect(
            "clicked", Handler.onSiguienteTurno)
        self.bt_finalizar_combate = Gtk.Button(label="Finalizar")
        self.bt_finalizar_combate.connect(
            "clicked", Handler.onFinalizarCombate)
        self.lbl_ronda = Gtk.Label(label="Ronda: 0")
        top_bar.pack_start(self.bt_iniciar_combate, False, False, 0)
        top_bar.pack_start(self.bt_saltar_turno, False, False, 0)
        top_bar.pack_start(self.bt_siguiente_turno, False, False, 0)
        top_bar.pack_start(self.bt_finalizar_combate, False, False, 0)
        top_bar.pack_end(self.lbl_ronda, False, False, 0)
        self.combat_main_box.pack_start(top_bar, False, False, 0)

        # --- Middle area ---
        mid_paned = Gtk.Paned(orientation=Gtk.Orientation.HORIZONTAL)
        mid_paned.set_position(350)

        # Left: combatants list
        left_box = Gtk.Box(
            orientation=Gtk.Orientation.VERTICAL, spacing=3)
        left_label = Gtk.Label(
            label="<b>Combatientes</b>", use_markup=True,
            xalign=0)
        left_label.set_margin_start(5)
        left_box.pack_start(left_label, False, False, 0)

        self.combat_list = Gtk.ListBox()
        self.combat_list.set_selection_mode(Gtk.SelectionMode.NONE)
        scroll_left = Gtk.ScrolledWindow()
        scroll_left.set_min_content_width(250)
        scroll_left.add(self.combat_list)
        left_box.pack_start(scroll_left, True, True, 0)

        # "Añadir todos los PNJs" button
        self.bt_add_all_pnjs = Gtk.Button(label="Añadir todos los PNJs")
        self.bt_add_all_pnjs.connect(
            "clicked", Handler.onAddAllPnjs)
        left_box.pack_start(self.bt_add_all_pnjs, False, False, 3)

        mid_paned.pack1(left_box, True, False)

        # Right: action panel
        right_box = Gtk.Box(
            orientation=Gtk.Orientation.VERTICAL, spacing=5)
        right_box.set_margin_start(10)
        right_box.set_margin_end(10)

        self.lbl_combat_status = Gtk.Label(
            label="Selecciona combatientes y pulsa Iniciar")
        self.lbl_combat_status.set_margin_top(10)
        right_box.pack_start(self.lbl_combat_status, False, False, 0)

        self.lbl_turno_actual = Gtk.Label(label="")
        right_box.pack_start(self.lbl_turno_actual, False, False, 0)

        # Target selector
        target_box = Gtk.Box(
            orientation=Gtk.Orientation.HORIZONTAL, spacing=5)
        target_box.pack_start(Gtk.Label(label="Objetivo:"),
                              False, False, 0)
        self.combo_objetivo = Gtk.ComboBoxText()
        target_box.pack_start(self.combo_objetivo, True, True, 0)
        right_box.pack_start(target_box, False, False, 0)

        # Weapon selector
        weapon_box = Gtk.Box(
            orientation=Gtk.Orientation.HORIZONTAL, spacing=5)
        weapon_box.pack_start(Gtk.Label(label="Arma:"),
                              False, False, 0)
        self.combo_arma = Gtk.ComboBoxText()
        weapon_box.pack_start(self.combo_arma, True, True, 0)
        right_box.pack_start(weapon_box, False, False, 0)

        # Magic / Distance checkboxes
        check_box = Gtk.Box(
            orientation=Gtk.Orientation.HORIZONTAL, spacing=10)
        self.check_magia_combate = Gtk.CheckButton(label="Magia")
        self.check_distancia_combate = Gtk.CheckButton(label="Distancia")
        check_box.pack_start(self.check_magia_combate, False, False, 0)
        check_box.pack_start(self.check_distancia_combate,
                             False, False, 0)
        right_box.pack_start(check_box, False, False, 0)

        # Bonus spinners
        bonus_box = Gtk.Box(
            orientation=Gtk.Orientation.HORIZONTAL, spacing=5)
        bonus_box.pack_start(Gtk.Label(label="Bonus:"), False, False, 0)
        self.spin_bonus_atk = Gtk.SpinButton.new_with_range(-100, 100, 1)
        self.spin_bonus_atk.set_value(0)
        bonus_box.pack_start(self.spin_bonus_atk, False, False, 0)
        bonus_box.pack_start(Gtk.Label(label="Def:"), False, False, 0)
        self.spin_bonus_def = Gtk.SpinButton.new_with_range(-100, 100, 1)
        self.spin_bonus_def.set_value(0)
        bonus_box.pack_start(self.spin_bonus_def, False, False, 0)
        right_box.pack_start(bonus_box, False, False, 0)

        # Action buttons
        action_btn_box = Gtk.Box(
            orientation=Gtk.Orientation.HORIZONTAL, spacing=5)
        self.bt_declarar_ataque = Gtk.Button(label="Declarar Ataque")
        self.bt_declarar_ataque.connect(
            "clicked", Handler.onDeclararAtaque)
        self.bt_resolver_ataque = Gtk.Button(label="Lanzar Dados")
        self.bt_resolver_ataque.set_sensitive(False)
        self.bt_resolver_ataque.connect(
            "clicked", Handler.onResolverAtaque)
        action_btn_box.pack_start(self.bt_declarar_ataque, True, True, 0)
        action_btn_box.pack_start(self.bt_resolver_ataque, True, True, 0)
        right_box.pack_start(action_btn_box, False, False, 0)

        # Result display
        self.lbl_combate_result = Gtk.Label(label="")
        self.lbl_combate_result.set_line_wrap(True)
        right_box.pack_start(self.lbl_combate_result, False, False, 5)

        mid_paned.pack2(right_box, True, False)
        self.combat_main_box.pack_start(mid_paned, True, True, 0)

        # --- Bottom: log ---
        log_label = Gtk.Label(
            label="<b>Registro</b>", use_markup=True, xalign=0)
        log_label.set_margin_start(5)
        self.combat_main_box.pack_start(log_label, False, False, 0)

        self.combat_log_view = Gtk.TextView()
        self.combat_log_view.set_editable(False)
        self.combat_log_view.set_wrap_mode(Gtk.WrapMode.WORD_CHAR)
        self.combat_log_buffer = self.combat_log_view.get_buffer()
        scroll_log = Gtk.ScrolledWindow()
        scroll_log.set_min_content_height(100)
        scroll_log.add(self.combat_log_view)
        self.combat_main_box.pack_start(scroll_log, False, True, 0)

        # Remove old combat tab (page 5 in the glade notebook)
        notebook.remove_page(5)

        # Add tab (disabled until partida is loaded)
        self.tab_combate_label = Gtk.Label(label="Combate")
        self.tab_combate_label.set_sensitive(False)
        notebook.append_page(self.combat_main_box, self.tab_combate_label)
        self.combat_main_box.show_all()

        # Refresh combat list when tab is selected
        notebook.connect("switch-page", self._on_combat_tab_switch)

        # State
        self.combat_manager = None
        self.set_combat_action_sensitive(False)

    def _on_combat_tab_switch(self, notebook, page, page_num):
        if page == self.combat_main_box:
            self.load_combat_list()

    def load_combat_list(self):
        children = self.combat_list.get_children()
        for child in children:
            self.combat_list.remove(child)

        if not self.partida:
            return

        personajes = self.con.get_personajes(self.partida.id)
        for pj in personajes:
            row = Gtk.ListBoxRow()
            hbox = Gtk.Box(
                orientation=Gtk.Orientation.HORIZONTAL, spacing=5)
            hbox.set_margin_start(5)
            hbox.set_margin_end(5)

            cb = Gtk.CheckButton(
                label=f"{pj.nombre} ({'PJ' if pj.is_pj else 'PNJ'})")
            cb.pj_id = pj.id
            cb.pj_is_pj = pj.is_pj
            hbox.pack_start(cb, True, True, 0)

            hp_label = Gtk.Label(
                label=f"HP {pj.hp} | ATQ {pj.combate}")
            hbox.pack_end(hp_label, False, False, 0)

            row.add(hbox)
            self.combat_list.add(row)

        self.combat_list.show_all()

    def set_combat_action_sensitive(self, sensitive):
        self.combo_objetivo.set_sensitive(sensitive)
        self.combo_arma.set_sensitive(sensitive)
        self.check_magia_combate.set_sensitive(sensitive)
        self.check_distancia_combate.set_sensitive(sensitive)
        self.spin_bonus_atk.set_sensitive(sensitive)
        self.spin_bonus_def.set_sensitive(sensitive)
        self.bt_declarar_ataque.set_sensitive(sensitive)
        self.bt_saltar_turno.set_sensitive(sensitive)
        self.bt_siguiente_turno.set_sensitive(sensitive)

    def refresh_combat_tab(self):
        if not self.combat_manager or not self.combat_manager.active:
            return

        mgr = self.combat_manager

        # Update round label
        self.lbl_ronda.set_label(f"Ronda: {mgr.round}")

        # Update combatants list (turn order)
        children = self.combat_list.get_children()
        for child in children:
            self.combat_list.remove(child)

        for i, c in enumerate(mgr.turn_order):
            row = Gtk.ListBoxRow()
            hbox = Gtk.Box(
                orientation=Gtk.Orientation.HORIZONTAL, spacing=5)
            hbox.set_margin_start(5)
            hbox.set_margin_end(5)

            icon = "⚔️" if c.team == "aliados" else "👹"
            marker = " ◄" if i == mgr.current_turn_index else ""
            act = " ✓" if c.has_acted else ""
            ini_info = f" (Inic {c.initiative_roll})" \
                if c.initiative_dice else ""
            label = Gtk.Label(
                label=f"{icon} {i + 1}. {c.nombre}  HP {c.hp}"
                      f"{ini_info}{marker}{act}")
            hbox.pack_start(label, False, False, 0)

            # Team switch button
            switch_btn = Gtk.Button(label="⇄")
            switch_btn.set_tooltip_text("Cambiar bando")
            switch_btn.pid = c.player_id
            switch_btn.connect(
                "clicked", Handler.onCambiarBando)
            hbox.pack_end(switch_btn, False, False, 0)

            row.add(hbox)
            self.combat_list.add(row)

        self.combat_list.show_all()

        # Update action panel
        current = mgr.get_current_combatant()
        if current:
            self.lbl_turno_actual.set_label(
                f"Turno de: {current.nombre} ({current.team})")

            # Populate target combo
            self.combo_objetivo.remove_all()
            targets = mgr.get_valid_targets(current.player_id)
            for t in targets:
                self.combo_objetivo.append(
                    str(t.player_id),
                    f"{t.nombre} (HP {t.hp})")
            if targets:
                self.combo_objetivo.set_active(0)

            # Populate weapon combo
            self.combo_arma.remove_all()
            self.combo_arma.append("-1", "----")
            self.combo_arma.set_active(0)
            for w in current.attack_weapons:
                ballesta = " ⚠recarga" if (
                    w.get('es_ballesta') and \
                    not current.ballesta_cargada) else ""
                self.combo_arma.append(
                    str(w['id']),
                    f"{w['nombre']} ({w['valor']:+d}){ballesta}")

        else:
            self.lbl_turno_actual.set_label("Sin turno activo")

        # Update buttons based on phase
        if mgr.phase == CombatPhase.WAITING:
            self.bt_declarar_ataque.set_sensitive(True)
            self.bt_resolver_ataque.set_sensitive(False)
            self.lbl_combate_result.set_label("")
        elif mgr.phase == CombatPhase.DECLARED:
            self.bt_declarar_ataque.set_sensitive(False)
            self.bt_resolver_ataque.set_sensitive(True)
            pa = mgr.pending_attack
            if pa:
                wn = pa['weapon']['nombre'] if pa['weapon'] else ''
                self.lbl_combate_result.set_label(
                    f"⏳ {pa['attacker_nombre']} ataca a "
                    f"{pa['defender_nombre']} con {wn}\n"
                    f"Esperando tirada...")
        elif mgr.phase == CombatPhase.RESOLVED:
            self.bt_declarar_ataque.set_sensitive(False)
            self.bt_resolver_ataque.set_sensitive(False)

        # Update log
        self.combat_log_buffer.set_text(
            "\n".join(mgr.log_entries[-20:]))

        # Check combat over
        winner = mgr.is_combat_over()
        if winner:
            self.lbl_combat_status.set_label(
                f"¡Combate finalizado! Ganan: {winner}")

        # Sync player window
        self.refresh_combat_window()

    def combat_log(self, msg):
        end_iter = self.combat_log_buffer.get_end_iter()
        self.combat_log_buffer.insert(end_iter, msg + "\n")

    def build_combat_window(self):
        combat_window = self.builder.get_object("combat_window")
        for child in combat_window.get_children():
            combat_window.remove(child)

        self.cw_main_box = Gtk.Box(
            orientation=Gtk.Orientation.VERTICAL, spacing=8)
        self.cw_main_box.set_margin_start(15)
        self.cw_main_box.set_margin_end(15)
        self.cw_main_box.set_margin_top(10)
        self.cw_main_box.set_margin_bottom(10)

        # Title
        title_hbox = Gtk.Box(
            orientation=Gtk.Orientation.HORIZONTAL)
        title = Gtk.Label(
            label="<b>COMBATE</b>", use_markup=True)
        title.set_markup('<span size="x-large" weight="bold">COMBATE</span>')
        title_hbox.pack_start(title, False, False, 0)
        self.cw_lbl_ronda = Gtk.Label(label="")
        title_hbox.pack_end(self.cw_lbl_ronda, False, False, 0)
        self.cw_main_box.pack_start(title_hbox, False, False, 5)

        # Main grid: initiative + last attack
        cw_grid = Gtk.Grid()
        cw_grid.set_column_spacing(30)
        cw_grid.set_row_spacing(5)
        cw_grid.set_column_homogeneous(True)

        # Left: initiative
        self.cw_init_box = Gtk.Box(
            orientation=Gtk.Orientation.VERTICAL, spacing=3)
        init_title = Gtk.Label(
            label="<b>INICIATIVA</b>", use_markup=True, xalign=0)
        self.cw_init_box.pack_start(init_title, False, False, 2)
        self.cw_init_list = Gtk.Box(
            orientation=Gtk.Orientation.VERTICAL, spacing=2)
        self.cw_init_box.pack_start(self.cw_init_list, True, True, 0)
        cw_grid.attach(self.cw_init_box, 0, 0, 1, 1)

        # Right: last attack
        self.cw_attack_box = Gtk.Box(
            orientation=Gtk.Orientation.VERTICAL, spacing=3)
        attack_title = Gtk.Label(
            label="<b>ÚLTIMO ATAQUE</b>", use_markup=True, xalign=0)
        self.cw_attack_box.pack_start(attack_title, False, False, 2)
        self.cw_attack_content = Gtk.Box(
            orientation=Gtk.Orientation.VERTICAL, spacing=3)
        self.cw_attack_box.pack_start(
            self.cw_attack_content, True, False, 0)
        cw_grid.attach(self.cw_attack_box, 1, 0, 1, 1)

        self.cw_main_box.pack_start(cw_grid, False, True, 10)

        # PJs section
        pjs_title = Gtk.Label(
            label="<b>PJS</b>", use_markup=True, xalign=0)
        self.cw_main_box.pack_start(pjs_title, False, False, 2)
        self.cw_pjs_box = Gtk.Box(
            orientation=Gtk.Orientation.VERTICAL, spacing=1)
        self.cw_main_box.pack_start(self.cw_pjs_box, False, False, 0)

        # PNJs section
        pnjs_title = Gtk.Label(
            label="<b>PNJS</b>", use_markup=True, xalign=0)
        self.cw_main_box.pack_start(pnjs_title, False, False, 5)
        self.cw_pnjs_box = Gtk.Box(
            orientation=Gtk.Orientation.VERTICAL, spacing=1)
        self.cw_main_box.pack_start(self.cw_pnjs_box, False, False, 0)

        # Log section
        log_title = Gtk.Label(
            label="<b>REGISTRO</b>", use_markup=True, xalign=0)
        self.cw_main_box.pack_start(log_title, False, False, 5)
        self.cw_log_view = Gtk.TextView()
        self.cw_log_view.set_editable(False)
        self.cw_log_view.set_wrap_mode(Gtk.WrapMode.WORD_CHAR)
        self.cw_log_buffer = self.cw_log_view.get_buffer()
        cw_scroll = Gtk.ScrolledWindow()
        cw_scroll.set_min_content_height(80)
        cw_scroll.add(self.cw_log_view)
        self.cw_main_box.pack_start(cw_scroll, True, True, 0)

        combat_window.add(self.cw_main_box)
        self.cw_main_box.show_all()

    def refresh_combat_window(self):
        if not hasattr(self, 'cw_init_list'):
            return

        mgr = self.combat_manager
        if not mgr or not mgr.active:
            # Clear everything
            self.cw_lbl_ronda.set_label("")
            for child in self.cw_init_list.get_children():
                self.cw_init_list.remove(child)
            for child in self.cw_attack_content.get_children():
                self.cw_attack_content.remove(child)
            for child in self.cw_pjs_box.get_children():
                self.cw_pjs_box.remove(child)
            for child in self.cw_pnjs_box.get_children():
                self.cw_pnjs_box.remove(child)
            return

        self.cw_lbl_ronda.set_label(f"Ronda: {mgr.round}")

        # Clear initiative list
        for child in self.cw_init_list.get_children():
            self.cw_init_list.remove(child)

        # Initiative
        for i, c in enumerate(mgr.turn_order):
            icon = "⚔️" if c.team == "aliados" else "👹"
            marker = " ◄" if i == mgr.current_turn_index else ""
            act = " ✓" if c.has_acted else ""
            ini_info = f" (Inic {c.initiative_roll})" \
                if c.initiative_dice else ""
            lbl = Gtk.Label(
                label=f"{icon} {i + 1}. {c.nombre}  <b>HP {c.hp}</b>"
                      f"{ini_info}{marker}{act}",
                use_markup=True, xalign=0)
            self.cw_init_list.pack_start(lbl, False, False, 0)
        self.cw_init_list.show_all()

        # Clear attack content
        for child in self.cw_attack_content.get_children():
            self.cw_attack_content.remove(child)

        # Last attack
        if mgr.pending_attack and mgr.phase == CombatPhase.DECLARED:
            pa = mgr.pending_attack
            self.cw_attack_content.pack_start(
                Gtk.Label(label=f"⚔️ {pa['attacker_nombre']} ataca a "
                                f"👹 {pa['defender_nombre']}", xalign=0),
                False, False, 0)
            if pa.get('weapon') and pa['weapon'].get('nombre'):
                w = pa['weapon']
                self.cw_attack_content.pack_start(
                    Gtk.Label(label=f"Arma: {w['nombre']} "
                                      f"({w.get('valor', 0):+d})",
                              xalign=0),
                    False, False, 0)
            if pa.get('magic'):
                self.cw_attack_content.pack_start(
                    Gtk.Label(label="🔮 Ataque mágico", xalign=0),
                    False, False, 0)
            self.cw_attack_content.pack_start(
                Gtk.Label(label="⏳ Esperando tirada...", xalign=0),
                False, False, 0)
        elif hasattr(self, 'last_combat_result') and \
                self.last_combat_result:
            r = self.last_combat_result
            wn = f" {r.get('weapon_nombre', '')}" if r.get(
                'weapon_nombre') else ""
            self.cw_attack_content.pack_start(
                Gtk.Label(label=f"🎲 {r['attacker_nombre']} → "
                                f"{r['defender_nombre']}{wn}",
                          xalign=0),
                False, False, 0)
            # Attacker breakdown
            atk_total = r['attacker_val'] + r['dado1'] + r.get(
                'weapon_bonus', 0) + r.get('bonus_atk', 0)
            atk_line = (
                f"⚔️ {r['attacker_nombre']}: "
                f"CO {r['attacker_val']} + 🎲{r['dado1']}")
            if r.get('weapon_bonus'):
                atk_line += f" + {r['weapon_bonus']}(arma)"
            if r.get('bonus_atk'):
                atk_line += f" + {r['bonus_atk']}(bonus)"
            atk_line += f" = {atk_total}"
            self.cw_attack_content.pack_start(
                Gtk.Label(label=atk_line, xalign=0), False, False, 0)

            # Defender breakdown
            def_total = r['defender_val'] + r['dado2'] + r.get(
                'bonus_def', 0)
            def_line = (
                f"🛡️ {r['defender_nombre']}: "
                f"CO {r['defender_val']} + 🎲{r['dado2']}")
            if r.get('bonus_def'):
                def_line += f" + {r['bonus_def']}(bonus)"
            def_line += f" = {def_total}"
            self.cw_attack_content.pack_start(
                Gtk.Label(label=def_line, xalign=0), False, False, 0)

            # Result
            if r.get('overkill'):
                res_label = "💀 ¡GOLPE CERTERO! Muerte instantánea"
            elif r['resultado'] > 0:
                res_label = f"→ {r['resultado']} de daño"
            elif r['resultado'] < 0 and not r.get('distance'):
                res_label = f"→ Ataque patético: {-r['resultado']} daño a sí mismo"
            elif r['resultado'] < 0 and r.get('distance'):
                res_label = "→ Disparo fallado"
            else:
                res_label = "→ Empate"
            self.cw_attack_content.pack_start(
                Gtk.Label(label=res_label, xalign=0, wrap=True),
                False, False, 0)
        elif mgr.log_entries:
            last = mgr.log_entries[-1]
            self.cw_attack_content.pack_start(
                Gtk.Label(label=last, xalign=0, wrap=True),
                False, False, 0)
        self.cw_attack_content.show_all()

        # Clear PJs/PNJs
        for child in self.cw_pjs_box.get_children():
            self.cw_pjs_box.remove(child)
        for child in self.cw_pnjs_box.get_children():
            self.cw_pnjs_box.remove(child)

        for c in mgr.combatants:
            stats = (
                f"{c.nombre}  <b>HP {c.hp}</b> | ATQ {c.combate}"
                f" | DEF {c.combate + c.defense_bonus}")
            lbl = Gtk.Label(label=stats, use_markup=True, xalign=0)
            if c.is_pj:
                self.cw_pjs_box.pack_start(lbl, False, False, 0)
            else:
                self.cw_pnjs_box.pack_start(lbl, False, False, 0)

        self.cw_pjs_box.show_all()
        self.cw_pnjs_box.show_all()

        # Update log (last 12 entries)
        self.cw_log_buffer.set_text(
            "\n".join(mgr.log_entries[-12:]))


class Handler:
    def onDestroy(self, *args):
        gui, con = get_utils()
        gui.exit()

    def onShowMain(self, *args):
        gui, con = get_utils()
        # oscurecer otras pestañas
        gui.tabs_start(False)

    def onCrearPartida(self, *args):
        gui, con = get_utils()
        enewpartida = gui.get_object("entry-partida")
        nombre = enewpartida.get_text()
        logger.debug('Crear partida: {}'.format(nombre))

        con.crear_partida(nombre)

        # reset input
        enewpartida.set_text('')

        # reload partida combo
        gui.load_partidas_combo()

    def onSeleccionarPartida(self, *args):
        gui, con = get_utils()
        # obtener partida seleccionada
        cselpartida = gui.get_object("combo-partida")
        active_iter = cselpartida.get_active_iter()

        # si no es null, cargar partida y habilitar pestañas
        if active_iter:
            id_partida = cselpartida.get_model()[active_iter][-2]
            logger.debug("Cargando partida id {}".format(id_partida))
            gui.partida = con.get_partida(id_partida)

            gui.tabs_start(True)

            # reiniciar datos
            gui.reiniciar_pjdict_stats()

            # cargar widgets pestaña partida
            gui.load_partida_info()
            gui.load_list_personajes()
            gui.limpiar_form_personaje()
            gui.load_personajes_combos()
            gui.load_personajes_disponibles_combos()
            gui.load_combat_list()

    def onBorrarPartida(self, *args):
        gui, con = get_utils()
        # obtener partida seleccionada
        cselpartida = gui.get_object("combo-partida")
        active_iter = cselpartida.get_active_iter()

        # si no es null, borrar partida, deshabilitar pestañas y recargar combo
        if active_iter:
            id_partida = cselpartida.get_model()[active_iter][-2]
            delpartida = con.get_partida(id_partida)
            current_partida = False
            if delpartida == gui.partida:
                current_partida = True

            logger.debug("Borrando partida id {}".format(id_partida))
            con.borrar_partida(id_partida)
            # comprobar si la partida que hemos borrado es la actual
            if current_partida:
                gui.tabs_start(False)

            gui.load_partidas_combo()
            gui.refrescar_lista_personajes()

    def onShowCombates(self, *args):
        gui, con = get_utils()
        combat_window = gui.builder.get_object("combat_window")
        gui.build_combat_window()
        combat_window.show_all()

    def onShowStats(self, *args):
        gui, con = get_utils()

        ## combat window ##
        stats_window = gui.builder.get_object("stats_window")
        stats_window.show_all()

        # delete example label
        row = gui.builder.get_object("deleteme-row")
        label = gui.builder.get_object("deleteme-label")

        gui._stats_label_attrs = label.get_attributes()

        # borrar
        lista_personajes = gui.builder.get_object("stats-list-pjs")
        children = lista_personajes.get_children()
        for child in children:
            lista_personajes.remove(child)


    def onEditPartida(self, *args):
        gui, con = get_utils()
        # obtener texto
        text_buffer = gui.get_object("text-partida-descripcion")\
                                .get_buffer()
        start = text_buffer.get_start_iter()
        end = text_buffer.get_end_iter()
        new_description = text_buffer.get_text(start, end, False)

        # obtener nombre
        entry_partida_nombre = gui.builder.get_object("entry-partida-name")
        new_nombre = entry_partida_nombre.get_text()

        con.editar_partida(gui.partida.id, new_nombre, new_description)
        gui.load_partidas_combo()

    def onGuardarEquipo(self, *args):
        gui, con = get_utils()
        entry_nombre = gui.get_object("entry-equipo-nombre")
        combo_mod = gui.get_object("combo-equipo-mod")
        spin_valor = gui.get_object("spin-equipo-valor")
        equipo_descripcion = gui.get_object("equipo-text-descripcion")
        spin_unidades = gui.get_object("spin-equipo-unidades")
        combo_equipo_asociado = gui.get_object("combo-equipo-asociado")

        nombre = entry_nombre.get_text()
        descripcion = equipo_descripcion.get_buffer().get_text(
            equipo_descripcion.get_buffer().get_start_iter(),
            equipo_descripcion.get_buffer().get_end_iter(),
            False
        )
        id_mod = 0
        valor = spin_valor.get_value_as_int()
        unidades = spin_unidades.get_value_as_int()

        mod_active_iter = combo_mod.get_active_iter()
        if mod_active_iter:
            id_mod = combo_mod.get_model()[mod_active_iter][-2]

        equipo_asociado = None
        eqa_active_iter = combo_equipo_asociado.get_active_iter()

        if eqa_active_iter:
            id_equipo_asociado = combo_equipo_asociado.get_model()[eqa_active_iter][-2]
            equipo_asociado = con.get_equipo(id_equipo=id_equipo_asociado)

        # fix when value comes negative
        if id_mod == -1:
            id_mod = 0

        is_create = False

        if not hasattr(gui, 'id_equipo_sel'):
            is_create = True
        elif not gui.id_equipo_sel:
            is_create = True

        if is_create:
            # create
            logger.debug('''Crear equipo: nombre {} / descripcion {} / id_mod {} / valor {}
            '''.format(nombre, descripcion, id_mod, valor))
            con.crear_equipo(
                nombre=nombre, descripcion=descripcion, valor=valor,
                id_mod=id_mod, unidades=unidades, equipo_asociado=equipo_asociado)
        else:
            # edit
            logger.debug('''Editar equipo: nombre {} / descripcion {} / id_mod {} / valor {}
            '''.format(nombre, descripcion, id_mod, valor))
            con.editar_equipo(
                id_equipo=gui.id_equipo_sel, nombre=nombre,
                descripcion=descripcion, valor=valor, id_mod=id_mod,
                unidades=unidades, equipo_asociado=equipo_asociado)
            gui.id_equipo_sel = None

        gui.limpiar_form_equipo()
        gui.refrescar_lista_equipo()
        gui.load_equipos_combo()
        gui.refrescar_lista_equipos_pj()

    def onNuevoEquipo(self, *args):
        gui, con = get_utils()

        gui.limpiar_form_equipo()
        gui.refrescar_lista_equipo()
        gui.load_equipos_combo()
        gui.refrescar_lista_equipos_pj()

        if hasattr(gui, 'id_equipo_sel'):
            gui.id_equipo_sel = None

    def onEditarEquipoButton(self, *args):
        gui, con = get_utils()

        # cargar valores en formulario
        entry_nombre = gui.get_object("entry-equipo-nombre")
        combo_mod = gui.get_object("combo-equipo-mod")
        spin_valor = gui.get_object("spin-equipo-valor")
        equipo_descripcion = gui.get_object("equipo-text-descripcion")
        spin_unidades = gui.get_object("spin-equipo-unidades")
        combo_equipo_asociado = gui.get_object("combo-equipo-asociado")

        equipo = con.get_equipo(args[0]['id_equipo'])

        entry_nombre.set_text(equipo.nombre)
        new_buffer = Gtk.TextBuffer()
        new_buffer.set_text(equipo.descripcion)
        equipo_descripcion.set_buffer(new_buffer)
        spin_valor.set_value(equipo.valor)
        spin_unidades.set_value(equipo.unidades)

        # set mod
        if equipo.mod:
            active_iter = gui.eqmod_iters[equipo.mod.id]
            combo_mod.set_active_iter(active_iter)

        # set equipo asociado
        if equipo.unidades:
            active_iter = gui.pjequi_iters[equipo.id]
            combo_equipo_asociado.set_active_iter(active_iter)

        # setear id_equipo_sel
        gui.id_equipo_sel = equipo.id

    def onBorrarEquipoButton(self, *args):
        gui, con = get_utils()
        id_equipo = args[0]['id_equipo']
        logger.debug('Borrando equipo con id {}'.format(id_equipo))
        con.borrar_equipo(id_equipo)
        gui.refrescar_lista_equipo()
        gui.load_equipos_combo()
        gui.refrescar_lista_equipos_pj()

    def onGuardarPersonajeButton(self, *args):
        gui, con = get_utils()
        entry_nombre = gui.get_object("entry-personaje-nombre")
        entry_profesion = gui.get_object("entry-personaje-profesion")
        combo_raza = gui.get_object("combo-personaje-raza")
        entry_pueblo = gui.get_object("entry-personaje-pueblo")
        spinner_hp = gui.get_object("spinner-personaje-hp")
        spinner_fuerza = gui.get_object("spinner-personaje-fuerza")
        spinner_agilidad = gui.get_object("spinner-personaje-agilidad")
        spinner_inteligencia = gui.get_object("spinner-personaje-inteligencia")
        spinner_carisma = gui.get_object("spinner-personaje-carisma")
        spinner_combate = gui.get_object("spinner-personaje-combate")
        spinner_conocimientos = gui.get_object("spinner-personaje-conocimientos")
        spinner_latrocinio = gui.get_object("spinner-personaje-latrocinio")
        spinner_magia = gui.get_object("spinner-personaje-magia")
        spinner_sociales = gui.get_object("spinner-personaje-sociales")
        text_notas = gui.get_object("text-personaje-notas")
        check_ispj = gui.get_object("check-personaje-ispj")

        ## llenando data
        data = {}
        # entries
        data['nombre'] = entry_nombre.get_text()
        data['profesion'] = entry_profesion.get_text()
        data['pueblo'] = entry_pueblo.get_text()
        # combo
        data['raza'] = 0

        raza_active_iter = combo_raza.get_active_iter()
        if raza_active_iter:
            data['raza'] = combo_raza.get_model()[raza_active_iter][-2]
        # spinners
        data['hp'] = spinner_hp.get_value_as_int()
        data['fuerza'] = spinner_fuerza.get_value_as_int()
        data['agilidad'] = spinner_agilidad.get_value_as_int()
        data['inteligencia'] = spinner_inteligencia.get_value_as_int()
        data['carisma'] = spinner_carisma.get_value_as_int()
        data['combate'] = spinner_combate.get_value_as_int()
        data['conocimientos'] = spinner_conocimientos.get_value_as_int()
        data['latrocinio'] = spinner_latrocinio.get_value_as_int()
        data['magia'] = spinner_magia.get_value_as_int()
        data['sociales'] = spinner_sociales.get_value_as_int()
        data['partida'] = gui.partida.id
        data['is_pj'] = check_ispj.get_active()

        # notas
        data['notas'] = text_notas.get_buffer().get_text(
            text_notas.get_buffer().get_start_iter(),
            text_notas.get_buffer().get_end_iter(),
            False
        )

        # validación
        valid = True

        # nombre lleno
        if not data['nombre'] or data['nombre'] == "":
            valid = False

        if not isinstance(data['raza'], int):
            valid = False

        if valid:
            is_create = False

            if not hasattr(gui, 'id_personaje_sel'):
                is_create = True
            elif not gui.id_personaje_sel:
                is_create = True

            if is_create:
                logger.debug('Crear personaje:')
                logger.debug(data)
                con.crear_personaje(data)
            else:
                logger.debug('Editar personaje')
                logger.debug(data)
                con.editar_personaje(gui.id_personaje_sel, data)
                gui.id_personaje_sel = None

            gui.limpiar_form_personaje()
            gui.refrescar_lista_personajes()
            gui.load_personajes_combos()
        else:
            logger.debug('Formulario no válido, ignorar')

    def onResetearHPPersonajeButton(self, *args):
        gui, con = get_utils()

        spinner_hp = gui.get_object("spinner-personaje-hp")
        spinner_fuerza = gui.get_object("spinner-personaje-fuerza")

        fuerza = spinner_fuerza.get_value_as_int()
        if fuerza >= 1 and fuerza <= 8:
            spinner_hp.set_value( fuerza * 3 )

    @classmethod
    def cargarLabelsAtaqueDefensa(cls):
        gui, con = get_utils()
        label_ataque = gui.get_object("label-personaje-ataque")
        label_defensa = gui.get_object("label-personaje-defensa")

        # calcular ataque y defensa (a lo cazurro)
        personaje = con.get_personaje(gui.id_personaje_sel)
        equipos = con.get_equipos_personaje(personaje.id)
        mods = con.get_mods()
        mod_ataque, mod_defensa = None, None
        for mod in mods:
            if mod.nombre == 'Ataque':
                mod_ataque = mod
            if mod.nombre == 'Defensa':
                mod_defensa = mod

        bonus_ataque = con.bonus_equipo_personaje(mod_ataque, personaje)
        bonus_defensa = con.bonus_equipo_personaje(mod_defensa, personaje)

        ataque  = personaje.combate + bonus_ataque
        defensa = personaje.combate + bonus_defensa

        label_ataque.set_text(str(ataque))
        label_defensa.set_text(str(defensa))

    def onEditarPersonajeButton(self, *args):
        gui, con = get_utils()

        # cargar valores en formulario
        entry_nombre = gui.get_object("entry-personaje-nombre")
        entry_profesion = gui.get_object("entry-personaje-profesion")
        combo_raza = gui.get_object("combo-personaje-raza")
        entry_pueblo = gui.get_object("entry-personaje-pueblo")
        spinner_hp = gui.get_object("spinner-personaje-hp")
        spinner_fuerza = gui.get_object("spinner-personaje-fuerza")
        spinner_agilidad = gui.get_object("spinner-personaje-agilidad")
        spinner_inteligencia = gui.get_object("spinner-personaje-inteligencia")
        spinner_carisma = gui.get_object("spinner-personaje-carisma")
        spinner_combate = gui.get_object("spinner-personaje-combate")
        spinner_conocimientos = gui.get_object("spinner-personaje-conocimientos")
        spinner_latrocinio = gui.get_object("spinner-personaje-latrocinio")
        spinner_magia = gui.get_object("spinner-personaje-magia")
        spinner_sociales = gui.get_object("spinner-personaje-sociales")
        text_notas = gui.get_object("text-personaje-notas")
        check_ispj = gui.get_object("check-personaje-ispj")

        personaje = con.get_personaje(args[0]['id_personaje'])

        entry_nombre.set_text(personaje.nombre)
        entry_profesion.set_text(personaje.profesion)
        entry_pueblo.set_text(personaje.pueblo)
        new_buffer = Gtk.TextBuffer()
        new_buffer.set_text(personaje.notas)
        text_notas.set_buffer(new_buffer)
        spinner_hp.set_value(personaje.hp)
        spinner_fuerza.set_value(personaje.fuerza)
        spinner_agilidad.set_value(personaje.agilidad)
        spinner_inteligencia.set_value(personaje.inteligencia)
        spinner_carisma.set_value(personaje.carisma)
        spinner_combate.set_value(personaje.combate)
        spinner_conocimientos.set_value(personaje.conocimientos)
        spinner_latrocinio.set_value(personaje.latrocinio)
        spinner_magia.set_value(personaje.magia)
        spinner_sociales.set_value(personaje.sociales)
        check_ispj.set_active(personaje.is_pj)

        # get active iter
        active_iter = gui.pjraza_iters[personaje.raza.id]
        combo_raza.set_active_iter(active_iter)

        # activar botón asignar equipo
        button_asignar = gui.get_object("button-personaje-equipo")
        button_asignar.set_sensitive(True)
        if not gui.bt_asignar_activado:
            # disconnect previous binds
            try:
                button_asignar.disconnect_by_func(Handler.onAsignarEquipo)
            except:
                pass

            gui.bt_asignar_activado = True
            button_asignar.connect("clicked", Handler.onAsignarEquipo)

        # activar botón resetear form
        button_resetear = gui.get_object("button-personaje-resetform")
        button_resetear.set_sensitive(True)
        if not gui.bt_reset_activado:
            # disconnect previous binds
            try:
                button_resetear.disconnect_by_func(Handler.onResetForm)
            except:
                pass

            gui.bt_reset_activado = True
            button_resetear.connect("clicked", Handler.onResetForm)

        # setear id_personaje_sel
        gui.id_personaje_sel = personaje.id
        gui.load_list_equipos_pj()
        Handler.cargarLabelsAtaqueDefensa()

    def onBorrarPersonajeButton(self, *args):
        gui, con = get_utils()
        id_personaje = args[0]['id_personaje']
        logger.debug('Borrando personaje con id {}'.format(id_personaje))
        con.borrar_personaje(id_personaje)
        gui.refrescar_lista_personajes()
        gui.load_personajes_combos()

    def onClonarPersonaje(self, *args):
        gui, con = get_utils()
        id_personaje = args[0]['id_personaje']
        id_partida = gui.partida.id
        logger.debug('Clonando personaje con id {}'.format(id_personaje))
        con.clonar_personaje(id_personaje, id_partida)
        gui.refrescar_lista_personajes()
        gui.load_personajes_combos()

    def onImportarPersonaje(self, *args):
        gui, con = get_utils()

        # obtener personaje seleccionado
        combo_avalpj = gui.get_object("combo-personaje-importar")
        active_iter = combo_avalpj.get_active_iter()

        # si no es null, asignar personaje
        if active_iter and gui.partida:
            id_personaje = combo_avalpj.get_model()[active_iter][-2]
            logger.debug('Importando personaje id {} a partida {}'.format(
                id_personaje, gui.partida.id
            ))
            con.asignar_personaje_partida(id_personaje, gui.partida.id)

            gui.load_personajes_combos()
            gui.load_list_personajes()
            gui.load_personajes_disponibles_combos()

    def onQuitarPersonaje(self, *args):
        gui, con = get_utils()
        id_personaje = args[0]['id_personaje']

        if id_personaje and gui.partida:
            con.quitar_personaje_partida(id_personaje, gui.partida.id)
            gui.load_personajes_combos()
            gui.load_list_personajes()
            gui.load_personajes_disponibles_combos()

    def onMultiplicarPersonaje(self, *args):
        gui, con = get_utils()

        # obtener el id del personaje
        # o del seleccionado actualmente
        # o del que entra por parámetros
        id_personaje = None
        id_partida = gui.partida.id

        if not hasattr(gui, 'id_personaje_sel') or not gui.id_personaje_sel and args:
            id_personaje = args[0].get('id_personaje', None)
        else:
            id_personaje = gui.id_personaje_sel

        # si no hay id no hacer nada
        if not id_personaje:
            return

        # obtener multiplo del spinner
        spinner_mult = gui.get_object("spinner-personaje-multiplicar")
        multiplo = spinner_mult.get_value_as_int()

        if multiplo == 0:
            return

        logger.debug('Multiplicando personaje con id {} por {}'.format(
            id_personaje, multiplo))
        con.multiplicar_personaje(id_personaje, id_partida, multiplo)
        gui.refrescar_lista_personajes()
        gui.load_personajes_combos()

        # resetear spinner
        spinner_mult.set_value(0)

    def onAsignarEquipo(self, *args):
        gui, con = get_utils()
        # obtener partida seleccionada
        combo_equipo = gui.get_object("combo-personaje-equipo")
        active_iter = combo_equipo.get_active_iter()

        # si no es null, cargar partida y habilitar pestañas
        if active_iter:
            id_equipo = combo_equipo.get_model()[active_iter][-2]
            logger.debug("Asignando equipo id {} a pj {}".format(id_equipo, gui.id_personaje_sel))
            con.asignar_equipo(gui.id_personaje_sel, id_equipo)
            gui.refrescar_lista_equipos_pj()
            Handler.cargarLabelsAtaqueDefensa()

    def onResetForm(self, *args):
        gui, con = get_utils()

        gui.limpiar_form_personaje()
        gui.refrescar_lista_personajes()
        gui.load_personajes_combos()
        gui.id_personaje_sel = None

    def onBorrarEquipoPjButton(self, *args):
        gui, con = get_utils()
        id_pj_equipo = args[0]['id_pj_equipo']
        logger.debug('Desasignando equipo con id {}'.format(id_pj_equipo))
        con.desasignar_equipo(id_pj_equipo)
        gui.refrescar_lista_equipos_pj()
        Handler.cargarLabelsAtaqueDefensa()

    def onChangeSelPjTirada(self, *args):
        gui, con = get_utils()

        typelabel = gui.get_object("label-tirada-tipo")
        nombrepj_label = gui.get_object("label-tirada-nombre-pj1")
        nombrepnj_label = gui.get_object("label-tirada-nombre-pnj")

        # comprobar que el combo tiene un valor de personaje
        cpjtirada = gui.get_object("combo-pj-tirada")
        cpjtirada_ai = cpjtirada.get_active_iter()

        # si no, borrar tipo de tirada y fuera
        if not cpjtirada_ai:
            typelabel.set_text('')
            return

        typelabel.set_text(gui.text_tirada_sinopo)

        # pintamos el nombre del personaje
        id_personaje = cpjtirada.get_model()[cpjtirada_ai][-2]
        pj = con.get_personaje(id_personaje)
        nombrepj_label.set_text(pj.nombre)

        # borramos el del pnj para que se pinte al seleccionar este combo
        nombrepnj_label.set_text('')

        # llamamos a sel mod
        args = (pj, nombrepj_label, None, None)
        Handler.onChangeSelModTirada(self, *args)

    def recortarCadena(self, cadena):
        if '(' in cadena:
            i = cadena.index('(') - 1
            cadena = cadena[:i]

        return cadena

    def onChangeSelModTirada(self, *args):
        gui, con = get_utils()
        typelabel = gui.get_object("label-tirada-tipo")

        # comprobar valor válido en el combo, si no borrar
        # añadimos al texto existente en tiradas el mod que se usa
        cmodtirada = gui.get_object("combo-mod-tirada")
        cmodtirada_ai = cmodtirada.get_active_iter()

        if not cmodtirada_ai:
            return

        # obtener texto mod
        id_mod = cmodtirada.get_model()[cmodtirada_ai][-2]
        modmodel = con.get_mod(id_mod)
        txt_mod = modmodel.nombre

        text_type = typelabel.get_text()

        # recortar cadena
        text_type = Handler.recortarCadena(self, text_type)

        new_type = '{} ({})'.format(text_type, txt_mod)
        typelabel.set_text(new_type)

        # actualizar valores de personaje
        pj = None
        pnj = None
        label_pj = gui.get_object("label-tirada-nombre-pj1")
        label_pnj = gui.get_object("label-tirada-nombre-pnj")

        cpjtirada = gui.get_object("combo-pj-tirada")
        cpjtirada_ai = cpjtirada.get_active_iter()
        cpnjtirada = gui.get_object("combo-pnj-tirada")
        cpnjtirada_ai = cpnjtirada.get_active_iter()

        if cpjtirada_ai:
            id_personaje = cpjtirada.get_model()[cpjtirada_ai][-2]
            pj = con.get_personaje(id_personaje)

        if cpnjtirada_ai:
            id_personaje = cpjtirada.get_model()[cpnjtirada_ai][-2]
            pnj = con.get_personaje(id_personaje)

        if pj:
            valor_mod_pj = con.bonus_mod_personaje(modmodel, pj)
            old_text = label_pj.get_text()
            old_text = Handler.recortarCadena(self, old_text)
            new_txt = '{} ({})'.format(old_text, valor_mod_pj)
            if old_text:
                label_pj.set_text(new_txt)

        if pnj:
            valor_mod_pnj = con.bonus_mod_personaje(modmodel, pnj)
            old_text = label_pnj.get_text()
            old_text = Handler.recortarCadena(self, old_text)
            new_txt = '{} ({})'.format(old_text, valor_mod_pnj)
            if old_text:
                label_pnj.set_text(new_txt)

    def onChangeSelPnjTirada(self, *args):
        gui, con = get_utils()

        typelabel = gui.get_object("label-tirada-tipo")
        nombrepnj_label = gui.get_object("label-tirada-nombre-pnj")

        # comprobar que el combo tiene un valor de personaje
        # si no, borrar tipo de tirada y fuera
        # pintamos que es tirada con oposición
        cpjtirada = gui.get_object("combo-pj-tirada")
        cpjtirada_ai = cpjtirada.get_active_iter()
        cpnjtirada = gui.get_object("combo-pnj-tirada")
        cpnjtirada_ai = cpnjtirada.get_active_iter()

        if not cpnjtirada_ai or not cpjtirada_ai:
            return

        typelabel.set_text(gui.text_tirada_conopo)

        # pintamos el nombre del personaje
        id_pnj = cpnjtirada.get_model()[cpnjtirada_ai][-2]
        pnj = con.get_personaje(id_pnj)
        nombrepnj_label.set_text(pnj.nombre)

        # llamamos a sel mod
        args = (None, None, pnj, nombrepnj_label)
        Handler.onChangeSelModTirada(self, *args)

    def borrarTiradaWindow(self, *args):
        gui, con = get_utils()

        typelabel = gui.get_object("label-tirada-tipo")
        nombrepj_label = gui.get_object("label-tirada-nombre-pj1")
        nombrepnj_label = gui.get_object("label-tirada-nombre-pnj")
        dadopj_label = gui.get_object("label-tirada-dado-pj1")
        dadopnj_label = gui.get_object("label-tirada-dado-pnj")
        tiradapj_label = gui.get_object("label-tirada-tirada-pj1")
        tiradapnj_label = gui.get_object("label-tirada-tirada-pnj") #
        resultadopj_label = gui.get_object("label-tirada-resultado-pj1")
        resultadopnj_label = gui.get_object("label-tirada-resultado-pnj")

        all_labels = (typelabel, nombrepj_label, nombrepnj_label, dadopj_label,
                        dadopnj_label, dadopnj_label, tiradapj_label,
                        tiradapnj_label, resultadopj_label, resultadopnj_label)

        for label in all_labels:
            label.set_text('')

    def onTirarSinOposicion(self, *args):
        gui, con = get_utils()

        # obtener personaje
        cpjtirada = gui.get_object("combo-pj-tirada")
        cpjtirada_ai = cpjtirada.get_active_iter()

        # obtener mod
        cmodtirada = gui.get_object("combo-mod-tirada")
        cmodtirada_ai = cmodtirada.get_active_iter()

        # obtener dificultad
        cdiftirada = gui.get_object("combo-dificultad-tirada")
        cdiftirada_ai = cdiftirada.get_active_iter()

        # obtener valor bonus
        spbonuspj = gui.get_object("spinner-bonuspj-tirada")
        bonus = spbonuspj.get_value_as_int()

        # tirar
        if cpjtirada_ai and cmodtirada_ai and cdiftirada_ai:
            id_personaje = cpjtirada.get_model()[cpjtirada_ai][-2]
            id_mod = cmodtirada.get_model()[cmodtirada_ai][-2]
            id_dificultad = cdiftirada.get_model()[cdiftirada_ai][-2]

            pjmodel = con.get_personaje(id_personaje)
            modmodel = con.get_mod(id_mod)
            difmodel = con.get_dificultad(id_dificultad)

            res = con.tirada_sin_oposicion(
                id_personaje, id_dificultad, id_mod, bonus
            )

            cuenta = res['pjvalue'] + res['dado'] + res['equipo_bonus'] + bonus
            symbol = '>' if res['resultado'] else '<'

            dado_pj1 = res['dado']
            pj1_mod_value = res['pjvalue']
            pj1_equipo_bonus = res['equipo_bonus']

            # formatear texto tirada
            txt_tirada = 'S{}+[{}]+E{}+B{} = {} {} D{}'.format(
                pj1_mod_value,
                dado_pj1,
                pj1_equipo_bonus,
                bonus,
                cuenta,
                symbol,
                res['dif'],
            )

            # formatear texto resultado
            txt_resultado = 'OK' if res['resultado'] else 'KO'

            # mostrar texto
            label_tirada = gui.get_object("label-tirso-tirada")
            label_resultado = gui.get_object("label-resso-tirada")
            label_tirada.set_text(txt_tirada)
            label_resultado.set_text(txt_resultado)

            ## mostrar pantalla personajes
            # mostrar tipo tirada completo
            type_text = '{} ({}) {}'.format(
                gui.text_tirada_sinopo,
                modmodel.nombre,
                difmodel.texto
            )
            label_type = gui.get_object("label-tirada-tipo")
            label_type.set_text(type_text)

            # mostramos etiqueta personaje con valor mod
            valor_mod_pj = con.bonus_mod_personaje(modmodel, pjmodel)
            txt_nombre_pj1 = '{} ({})'.format(pjmodel.nombre, valor_mod_pj)
            pj_label = gui.get_object("label-tirada-nombre-pj1")
            pj_label.set_text(txt_nombre_pj1)

            # borramos posible pnj en oposición
            pnj_label = gui.get_object("label-tirada-nombre-pnj")
            pnj_label.set_text('')

            # mostramos dado
            dado_label_pj1 = gui.get_object("label-tirada-dado-pj1")
            dado_label_pj1.set_text(str(dado_pj1))

            # formateamos y mostramos cuenta
            txt_tirada_pj1 = \
                "\t{}:\t {}\
                \n\tDado:\t\t[{}]\
                \n\tEquipo:\t\t {}\
                \n\tBonus:\t\t {}\
                \n\tTotal:\t\t {}\
                \n\tResultado: {} {} Dificulad: {}".format(
                modmodel.nombre,
                pj1_mod_value,
                dado_pj1,
                pj1_equipo_bonus,
                bonus,
                cuenta,
                cuenta,
                symbol,
                res['dif']
            )
            label_tirada_pj1 = gui.get_object("label-tirada-tirada-pj1")
            label_tirada_pj1.set_text(txt_tirada_pj1)

            # mostramos el resultado final
            texto_final_ok = '{} lo ha logrado'
            texto_final_ko = '{} ha fracasado'
            texto_final = texto_final_ok if res['resultado'] else texto_final_ko
            texto_final = texto_final.format(pjmodel.nombre)
            label_fin_pj1 = gui.get_object("label-tirada-resultado-pj1")
            label_fin_pj1.set_text(texto_final)


    def onBorrarSinOposicion(self, *args):
        gui, con = get_utils()

        # borrar labels
        label_tirada = gui.get_object("label-tirso-tirada")
        label_resultado = gui.get_object("label-resso-tirada")
        label_tirada.set_text('')
        label_resultado.set_text('')

        # resetear spinners
        spin_bonuspj = gui.get_object("spinner-bonuspj-tirada")
        spin_bonuspnj = gui.get_object("spinner-bonuspnj-tirada")
        spin_bonuspj.set_value(0)
        spin_bonuspnj.set_value(0)

        Handler.borrarTiradaWindow(self, *args)

    def onTirarConOposicion(self, *args):
        gui, con = get_utils()

        # obtener personaje
        cpjtirada = gui.get_object("combo-pj-tirada")
        cpjtirada_ai = cpjtirada.get_active_iter()

        # obtener mod
        cmodtirada = gui.get_object("combo-mod-tirada")
        cmodtirada_ai = cmodtirada.get_active_iter()

        # obtener pnj
        cpnjtirada = gui.get_object("combo-pnj-tirada")
        cpnjtirada_ai = cpnjtirada.get_active_iter()

        # obtener valor bonus pj
        spbonuspj = gui.get_object("spinner-bonuspj-tirada")
        bonus_pj = spbonuspj.get_value_as_int()

        # obtener valor bonus pnj
        spbonuspnj = gui.get_object("spinner-bonuspnj-tirada")
        bonus_pnj = spbonuspnj.get_value_as_int()

        # tirar
        if cpjtirada_ai and cmodtirada_ai and cpnjtirada:
            id_personaje = cpjtirada.get_model()[cpjtirada_ai][-2]
            id_pnj = cpnjtirada.get_model()[cpnjtirada_ai][-2]
            id_mod = cmodtirada.get_model()[cmodtirada_ai][-2]

            pjmodel = con.get_personaje(id_personaje)
            pnjmodel = con.get_personaje(id_pnj)
            modmodel = con.get_mod(id_mod)

            res = con.tirada_con_oposicion(
                id_personaje,
                id_pnj,
                id_mod,
                bonus_pj,
                bonus_pnj
            )

            cuenta_pj = res['pjvalue'] + res['dado1'] + res['equipo_bonus_pj1'] + bonus_pj
            cuenta_pnj = res['pnjvalue'] + res['dado2'] + res['equipo_bonus_pnj'] + bonus_pj
            symbol = '>' if res['resultado'] else '<'

            pj1_mod_value = res['pjvalue']
            dado_pj1 = res['dado1']
            pj1_equipo_bonus = res['equipo_bonus_pj1']

            pnj_mod_value = res['pnjvalue']
            dado_pnj = res['dado2']
            pnj_equipo_bonus = res['equipo_bonus_pnj']

            # formatear texto tirada
            txt_tirada = 'S{}+[{}]+E{}+B{} = {} {} {} = S{}+[{}]+E{}+B{}'.format(
                pj1_mod_value,
                dado_pj1,
                pj1_equipo_bonus,
                bonus_pj,
                cuenta_pj,
                symbol,
                cuenta_pnj,
                pnj_mod_value,
                dado_pnj,
                pnj_equipo_bonus,
                bonus_pnj,
            )

            # formatear texto resultado
            txt_resultado = 'PJ GANA' if res['resultado'] else 'PJ PIERDE'

            # mostrar texto
            label_tirada = gui.get_object("label-tirco-tirada")
            label_resultado = gui.get_object("label-resco-tirada")
            label_tirada.set_text(txt_tirada)
            label_resultado.set_text(txt_resultado)

            ## mostrar pantalla personajes
            # mostrar tipo tirada completo
            type_text = '{} ({})'.format(
                gui.text_tirada_conopo,
                modmodel.nombre
            )
            label_type = gui.get_object("label-tirada-tipo")
            label_type.set_text(type_text)

            # mostramos etiqueta pj1 y pnj con valor mod
            valor_mod_pj = con.bonus_mod_personaje(modmodel, pjmodel)
            txt_nombre_pj1 = '{} ({})'.format(pjmodel.nombre, valor_mod_pj)
            pj_label = gui.get_object("label-tirada-nombre-pj1")
            pj_label.set_text(txt_nombre_pj1)

            valor_mod_pnj = con.bonus_mod_personaje(modmodel, pnjmodel)
            txt_nombre_pnj = '{} ({})'.format(pnjmodel.nombre, valor_mod_pnj)
            pnj_label = gui.get_object("label-tirada-nombre-pnj")
            pnj_label.set_text(txt_nombre_pnj)

            # mostramos dados
            dado_label_pj1 = gui.get_object("label-tirada-dado-pj1")
            dado_label_pj1.set_text(str(dado_pj1))

            dado_label_pnj = gui.get_object("label-tirada-dado-pnj")
            dado_label_pnj.set_text(str(dado_pnj))

            # formateamos y mostramos cuenta
            txt_tmpl = "\t{}:\t {}\
            \n\tDado:\t\t[{}]\
            \n\tEquipo:\t\t {}\
            \n\tBonus:\t\t {}\
            \n\tTotal:\t\t {}"

            txt_tirada_pj1 = txt_tmpl.format(
                modmodel.nombre,
                pj1_mod_value,
                dado_pj1,
                pj1_equipo_bonus,
                bonus_pj,
                cuenta_pj,
            )
            label_tirada_pj1 = gui.get_object("label-tirada-tirada-pj1")
            label_tirada_pj1.set_text(txt_tirada_pj1)

            txt_tirada_pnj = txt_tmpl.format(
                modmodel.nombre,
                pnj_mod_value,
                dado_pnj,
                pnj_equipo_bonus,
                bonus_pnj,
                cuenta_pnj,
            )
            label_tirada_pnj = gui.get_object("label-tirada-tirada-pnj")
            label_tirada_pnj.set_text(txt_tirada_pnj)

            # mostramos el resultado final
            texto_final_ok = '{} lo ha logrado'
            texto_final_ko = '{} ha fracasado'

            texto_final_pj1 = texto_final_ok if res['resultado'] else texto_final_ko
            texto_final_pj1 = texto_final_pj1.format(pjmodel.nombre)
            label_fin_pj1 = gui.get_object("label-tirada-resultado-pj1")
            label_fin_pj1.set_text(texto_final_pj1)

            texto_final_pnj = texto_final_ok if not res['resultado'] else texto_final_ko
            texto_final_pnj = texto_final_pnj.format(pnjmodel.nombre)
            label_fin_pnj = gui.get_object("label-tirada-resultado-pnj")
            label_fin_pnj.set_text(texto_final_pnj)

    def onBorrarConOposicion(self, *args):
        gui, con = get_utils()
        # borrar texto en los labels
        label_tirada = gui.get_object("label-tirco-tirada")
        label_resultado = gui.get_object("label-resco-tirada")
        label_tirada.set_text('')
        label_resultado.set_text('')
        # resetear spinners
        spin_bonuspj = gui.get_object("spinner-bonuspj-tirada")
        spin_bonuspnj = gui.get_object("spinner-bonuspnj-tirada")
        spin_bonuspj.set_value(0)
        spin_bonuspnj.set_value(0)

        Handler.borrarTiradaWindow(self, *args)

    def onSeleccionarPj(self, *args):
        gui, con = get_utils()

        # obtener personaje
        cpjini = gui.get_object("combo-pj-combate")
        cpjini_ai = cpjini.get_active_iter()

        if cpjini_ai:
            id_pj = cpjini.get_model()[cpjini_ai][-2]
            personaje = con.get_personaje(id_pj)
            # configurar variable de pj
            gui.id_pj_ini = personaje.id
            spin_hp_pj = gui.get_object("spin-hppj-combate")
            spin_hp_pj.set_value(personaje.hp)
            # poner nombre
            nombre_hp = '{} ({})'.format(personaje.nombre, personaje.hp)
            label_inipj = gui.get_object("label-tirarini-nombre-pj1")
            label_inipj.set_text(nombre_hp)

    def onSeleccionarPnj(self, *args):
        gui, con = get_utils()

        # obtener personaje
        cpnjini = gui.get_object("combo-pnj-combate")
        cpnjini_ai = cpnjini.get_active_iter()

        if cpnjini_ai:
            id_pnj = cpnjini.get_model()[cpnjini_ai][-2]
            personaje = con.get_personaje(id_pnj)
            # configurar variable de pnj
            gui.id_pnj_ini = personaje.id
            spin_hp_pnj = gui.get_object("spin-hppnj-combate")
            spin_hp_pnj.set_value(personaje.hp)
            # poner nombre y hp
            nombre_hp = '{} ({})'.format(personaje.nombre, personaje.hp)
            label_inipnj = gui.get_object("label-tirarini-nombre-pnj")
            label_inipnj.set_text(nombre_hp)

    def onChangevaluePjHp(self, *args):
        gui, con = get_utils()

        if gui.id_pj_ini:
            new_hp = self.get_value_as_int()
            personaje = con.editar_personaje(gui.id_pj_ini, { 'hp': new_hp })
            gui.refrescar_lista_personajes()

    def onChangevaluePnjHp(self, *args):
        gui, con = get_utils()

        if gui.id_pnj_ini:
            new_hp = self.get_value_as_int()
            personaje = con.editar_personaje(gui.id_pnj_ini, { 'hp': new_hp })
            gui.refrescar_lista_personajes()

    def onResetearPj(self, *args):
        gui, con = get_utils()

        is_pj = args[0]['is_pj']
        combo_pj = None
        combo_pj_ai = None
        hp_spinner = None

        if is_pj:
            # obtener personaje
            combo_pj = gui.get_object("combo-pj-combate")
            combo_pj_ai = combo_pj.get_active_iter()
            hp_spinner = gui.get_object("spin-hppj-combate")
        else:
            # obtener pnj
            combo_pj = gui.get_object("combo-pnj-combate")
            combo_pj_ai = combo_pj.get_active_iter()
            hp_spinner = gui.get_object("spin-hppnj-combate")

        # resetear el personaje adecuado y refrescar spinner
        if combo_pj and combo_pj_ai:
            id_pj = combo_pj.get_model()[combo_pj_ai][-2]
            new_hp = con.restaurar_personaje(id_pj)
            hp_spinner.set_value(new_hp)
            gui.refrescar_lista_personajes()

    def onTirarIniciativa(self, *args):
        gui, con = get_utils()

        # obtener personaje
        cpjini = gui.get_object("combo-pj-combate")
        cpjini_ai = cpjini.get_active_iter()

        # obtener pnj
        cpnjini = gui.get_object("combo-pnj-combate")
        cpnjnini_ai = cpnjini.get_active_iter()

        # obtener valor bonus pj
        spbonuspj = gui.get_object("spin-bonusinipj-combate")
        bonus_pj = spbonuspj.get_value_as_int()

        # obtener valor bonus pnj
        spbonuspnj = gui.get_object("spin-bonusinipnj-combate")
        bonus_pnj = spbonuspnj.get_value_as_int()

        # obtener check magia
        ckmagia = gui.get_object("check-magia-partida")
        magia = ckmagia.get_active()

        # tirar
        if cpjini_ai and cpnjnini_ai:
            id_pj = cpjini.get_model()[cpjini_ai][-2]
            id_pnj = cpnjini.get_model()[cpnjnini_ai][-2]
            res = con.iniciativa(id_pj, id_pnj, magia, bonus_pj, bonus_pnj)

            pjmodel = con.get_personaje(id_pj)
            pnjmodel = con.get_personaje(id_pnj)
            nombre_pj = pjmodel.nombre
            nombre_pnj = pnjmodel.nombre

            cuenta_pj = res['pjagil'] + res['dado1'] + res['equipo_bonus_pj1'] + bonus_pj
            cuenta_pnj = res['pnjagil'] + res['dado2'] + res['equipo_bonus_pnj'] + bonus_pnj
            symbol = '>' if res['resultado'] else '<'
            magia_pjtx  = ''
            magia_pjtxfmt = ''
            magia_pnjtx = ''
            magia_pnjtxfmt = ''

            if magia:
                cuenta_pj = cuenta_pj + res['magia_pjvalue'] +\
                    res['equipom_bonus_pj1']
                cuenta_pnj = cuenta_pnj + res['magia_pnjvalue'] +\
                    res['equipom_bonus_pnj']

                magia_pjtx = '+M{}+m{}'.format(
                    res['magia_pjvalue'],
                    res['equipom_bonus_pj1']
                )

                magia_pjtxfmt = \
                    "Magia:\t\t {}\
                    \n\tEquipo mágico:\t {}".format(
                        res['magia_pjvalue'],
                        res['equipom_bonus_pj1']
                )

                magia_pnjtx = '+M{}+m{}'.format(
                    res['magia_pnjvalue'],
                    res['equipom_bonus_pnj']
                )

                magia_pnjtxfmt = \
                    "Magia:\t\t {}\
                    \n\tEquipo mágico:\t {}".format(
                        res['magia_pnjvalue'],
                        res['equipom_bonus_pnj']
                )

            # formatear texto tirada
            txt_tirada = 'A{}+[{}]+E{}+B{}{} = {} {} {} = A{}+[{}]+E{}+B{}{}'.format(
                res['pjagil'],
                res['dado1'],
                res['equipo_bonus_pj1'],
                bonus_pj,
                magia_pjtx,
                cuenta_pj,
                symbol,
                cuenta_pnj,
                res['pnjagil'],
                res['dado2'],
                res['equipo_bonus_pnj'],
                bonus_pnj,
                magia_pnjtx,
            )

            txt_tirada_pj1 = \
                "\tAgilidad:\t {}\
                \n\tDado:\t\t[{}]\
                \n\tEquipo:\t\t {}\
                \n\tBonus:\t\t {}\
                \n\t{}\
                \n\tTotal:\t\t {}".format(
                res['pjagil'],
                res['dado1'],
                res['equipo_bonus_pj1'],
                bonus_pj,
                magia_pjtxfmt,
                cuenta_pj
            )

            txt_tirada_pnj = \
                "\tAgilidad:\t {}\
                \n\tDado:\t\t[{}]\
                \n\tEquipo:\t\t {}\
                \n\tBonus:\t\t {}\
                \n\t{}\
                \n\tTotal:\t\t {}".format(
                res['pnjagil'],
                res['dado2'],
                res['equipo_bonus_pnj'],
                bonus_pnj,
                magia_pnjtxfmt,
                cuenta_pnj
            )

            # formatear texto resultado
            txt_resultado = 'PJ ATACA | PNJ DEFIENDE' if res['resultado'] else 'PNJ ATACA | PJ DEFIENDE'

            if res['resultado']:
                txt_resultado1 = '{} ATACA'.format(nombre_pj)
                txt_resultado2 = '{} DEFIENDE'.format(nombre_pnj)
            else:
                txt_resultado1 = '{} DEFIENDE'.format(nombre_pj)
                txt_resultado2 = '{} ATACA'.format(nombre_pnj)

            # mostrar texto
            label_tirada = gui.get_object("label-tirarini-combate")
            label_tirada_pj1 = gui.get_object("label-tirarini-combate-pj1")
            label_tirada_pnj = gui.get_object("label-tirarini-combate-pnj")
            label_nombre_pj1 = gui.get_object("label-tirarini-nombre-pj1")
            label_nombre_pnj = gui.get_object("label-tirarini-nombre-pnj")
            label_dado_pj1 = gui.get_object("label-tirarini-dado-pj1")
            label_dado_pnj = gui.get_object("label-tirarini-dado-pnj")

            label_resultado = gui.get_object("label-resultini-combate")
            label_resultado_pj1 = gui.get_object("label-resultini-combate-pj1")
            label_resultado_pnj = gui.get_object("label-resultini-combate-pnj")

            nombrepj_hp = '{} ({})'.format(nombre_pj, pjmodel.hp)
            nombrepnj_hp = '{} ({})'.format(nombre_pnj, pnjmodel.hp)

            label_tirada.set_text(txt_tirada)
            label_tirada_pj1.set_text(txt_tirada_pj1)
            label_tirada_pnj.set_text(txt_tirada_pnj)
            label_nombre_pj1.set_text(nombrepj_hp)
            label_nombre_pnj.set_text(nombrepnj_hp)
            label_dado_pj1.set_text(str(res['dado1']))
            label_dado_pnj.set_text(str(res['dado2']))

            label_resultado.set_text(txt_resultado)
            label_resultado_pj1.set_text(txt_resultado1)
            label_resultado_pnj.set_text(txt_resultado2)

            # setear variables
            gui.ataca_pj       = True  if res['resultado'] else False
            gui.id_pj_ataca    = id_pj  if res['resultado'] else id_pnj
            gui.id_pj_defiende = id_pnj if res['resultado'] else id_pj

            # habilitar botones de combate
            gui.connect_combat_buttons(True)

    def onTirarCombate(self, *args):
        gui, con = get_utils()

        # obtener valor bonus pj
        spbonuspj = gui.get_object("spin-bonuscombpj-combate")
        bonus_pj = spbonuspj.get_value_as_int()

        # obtener valor bonus pnj
        spbonuspnj = gui.get_object("spin-bonuscombpnj-combate")
        bonus_pnj = spbonuspnj.get_value_as_int()

        # obtener check magia
        ckmagia = gui.get_object("check-magia-partida")
        magia = ckmagia.get_active()

        # obtener check distancia
        ckdistancia = gui.get_object("check-distancia-partida")
        distancia = ckdistancia.get_active()

        print('Distancia vale: {}'.format(distancia))

        # tirar
        if gui.ataca_pj != None and gui.id_pj_ataca and gui.id_pj_defiende:
            id_pj = gui.id_pj_ataca if gui.ataca_pj else gui.id_pj_defiende
            id_pnj = gui.id_pj_ataca if not gui.ataca_pj else gui.id_pj_defiende

            nombre_pj = con.get_personaje(id_pj).nombre
            nombre_pnj = con.get_personaje(id_pnj).nombre

            bonus_pataca = bonus_pj
            bonus_pdefiende = bonus_pnj

            if not gui.ataca_pj:
                bonus_pataca = bonus_pnj
                bonus_pdefiende = bonus_pj

            res = con.combate(gui.id_pj_ataca, gui.id_pj_defiende, magia,
                                bonus_pataca, bonus_pdefiende, distancia)

            cuenta_pataca = res['pataca_val'] + res['dado1'] + res['equipo_bonus_pata'] + bonus_pataca
            cuenta_pdefie = res['pdefiende_val'] + res['dado2'] + res['equipo_bonus_pdef'] + bonus_pdefiende

            if magia:
                cuenta_pataca = res['pataca_magia'] + res['dado1'] + res['equipom_bonus_pata'] + bonus_pataca
                cuenta_pdefie = res['pdefiende_magia'] + res['dado2'] + res['equipom_bonus_pdef'] + bonus_pdefiende

            symbol = '='
            if res['resultado'] > 0:
                symbol = '>'
            elif res['resultado'] < 0:
                symbol = '<'

            magia_patacatx  = ''
            magia_pdefietx = ''

            # formatear texto tirada
            txt_tirada = 'A{}+[{}]+E{}+B{} = {} {} {} = D{}+[{}]+E{}+B{}'.format(
                res['pataca_val'],
                res['dado1'],
                res['equipo_bonus_pata'],
                bonus_pataca,
                cuenta_pataca,
                symbol,
                cuenta_pdefie,
                res['pdefiende_val'],
                res['dado2'],
                res['equipo_bonus_pdef'],
                bonus_pdefiende,
            )

            pj1_accion = ''
            pj1_combate = ''
            pj1_combate_m = ''
            pj1_dado = ''
            pj1_equipo = ''
            pj1_equipo_m = ''
            pj1_bonus = ''
            pj1_cuenta = ''

            pnj_accion = ''
            pnj_combate = ''
            pnj_combate_m = ''
            pnj_dado = ''
            pnj_equipo = ''
            pnj_equipo_m = ''
            pnj_bonus = ''
            pnj_cuenta = ''


            if gui.ataca_pj:
                pj1_accion = 'Ataque\t'
                pj1_combate = res['pataca_val']
                pj1_dado = res['dado1']
                pj1_equipo = res['equipo_bonus_pata']
                pj1_bonus = bonus_pataca
                pj1_cuenta = cuenta_pataca

                pnj_accion = 'Defensa'
                pnj_combate = res['pdefiende_val']
                pnj_dado = res['dado2']
                pnj_equipo = res['equipo_bonus_pdef']
                pnj_bonus = bonus_pdefiende
                pnj_cuenta = cuenta_pdefie

                if magia:
                    pj1_accion = 'Ataque mágico'
                    pj1_combate_m = res['pataca_magia']
                    pj1_equipo_m = res['equipom_bonus_pata']

                    pnj_accion = 'Defensa mágica'
                    pnj_combate_m = res['pdefiende_magia']
                    pnj_equipo_m = res['equipom_bonus_pdef']
            else:
                pj1_accion = 'Defensa'
                pj1_combate = res['pdefiende_val']
                pj1_dado = res['dado2']
                pj1_equipo = res['equipo_bonus_pdef']
                pj1_bonus = bonus_pdefiende
                pj1_cuenta = cuenta_pdefie

                pnj_accion = 'Ataque\t'
                pnj_combate = res['pataca_val']
                pnj_dado = res['dado1']
                pnj_equipo = res['equipo_bonus_pata']
                pnj_bonus = bonus_pataca
                pnj_cuenta = cuenta_pataca

                if magia:
                    pj1_accion = 'Defensa mágica'
                    pj1_combate_m = res['pdefiende_magia']
                    pj1_equipo_m = res['equipom_bonus_pdef']

                    pnj_accion = 'Ataque mágico'
                    pnj_combate_m = res['pataca_magia']
                    pnj_equipo_m = res['equipom_bonus_pata']


            txt_tirada_pj1 = \
                "\t{}:\t {}\
                \n\tDado:\t\t[{}]\
                \n\tEquipo:\t\t {}\
                \n\tBonus:\t\t {}\
                \n\tTotal:\t\t {}".format(
                pj1_accion,
                pj1_combate,
                pj1_dado,
                pj1_equipo,
                pj1_bonus,
                pj1_cuenta,
            )

            txt_tirada_pnj = \
                "\t{}:\t {}\
                \n\tDado:\t\t[{}]\
                \n\tEquipo:\t\t {}\
                \n\tBonus:\t\t {}\
                \n\tTotal:\t\t {}".format(
                pnj_accion,
                pnj_combate,
                pnj_dado,
                pnj_equipo,
                pnj_bonus,
                pnj_cuenta,
            )


            if magia:
                txt_tirada = 'AM{}+[{}]+E{}+B{} = {} {} {} = DM{}+[{}]+E{}+B{}'.format(
                    res['pataca_magia'],
                    res['dado1'],
                    res['equipom_bonus_pata'],
                    bonus_pataca,
                    cuenta_pataca,
                    symbol,
                    cuenta_pdefie,
                    res['pdefiende_magia'],
                    res['dado2'],
                    res['equipom_bonus_pdef'],
                    bonus_pdefiende,
                )

                txt_tirada_pj1 = \
                    "\t{}:\t {}\
                    \n\tDado:\t\t[{}]\
                    \n\tEquipo:\t\t {}\
                    \n\tBonus:\t\t {}\
                    \n\tTotal:\t\t {}".format(
                    pj1_accion,
                    pj1_combate_m,
                    pj1_dado,
                    pj1_equipo_m,
                    pj1_bonus,
                    pj1_cuenta,
                )

                txt_tirada_pnj = \
                    "\t{}:\t {}\
                    \n\tDado:\t\t[{}]\
                    \n\tEquipo:\t\t {}\
                    \n\tBonus:\t\t {}\
                    \n\tTotal:\t\t {}".format(
                    pnj_accion,
                    pnj_combate_m,
                    pnj_dado,
                    pnj_equipo_m,
                    pnj_bonus,
                    pnj_cuenta,
                )

            # formatear texto resultado
            txt_resultado = ''
            txt_resultado_pj1 = ''
            txt_resultado_pnj = ''

            nombre_pataca = res['pataca'].nombre.upper()
            nombre_pdefie = res['pdefiende'].nombre.upper()

            if res['resultado'] != 0:
                if res['overkill']:
                    txt_resultado = '{} ES TOTALMENTE ANIQUILADX!!'.format(nombre_pdefie)
                    txt_resultado_pj1 = '' if gui.ataca_pj else txt_resultado
                    txt_resultado_pnj = '' if not gui.ataca_pj else txt_resultado
                elif res['resultado'] > 0:
                    txt_resultado = '{} RECIBE {} HERIDAS'.format(nombre_pdefie, res['resultado'])
                    txt_resultado_pj1 = '' if gui.ataca_pj else txt_resultado
                    txt_resultado_pnj = '' if not gui.ataca_pj else txt_resultado
                elif res['resultado'] < 0:
                    txt_resultado = '{} FALLA Y SE HACE {} HERIDAS'.format(nombre_pataca, res['resultado'] * -1)

                    if distancia: # la distancia evita el ataque patético
                        txt_resultado = '{} ERRA SU DISPARO'.format(nombre_pataca)

                    txt_resultado_pj1 = '' if not gui.ataca_pj else txt_resultado
                    txt_resultado_pnj = '' if gui.ataca_pj else txt_resultado
            else:
                txt_resultado = 'EMPATE'
                txt_resultado_pj1 = txt_resultado
                txt_resultado_pnj = txt_resultado

            # mostrar texto
            label_tirada = gui.get_object("label-tirarcom-combate")
            label_tirada_pj1 = gui.get_object("label-tirarcom-combate-pj1")
            label_tirada_pnj = gui.get_object("label-tirarcom-combate-pnj")
            label_nombre_pj1 = gui.get_object("label-tirarcom-nombre-pj1")
            label_nombre_pnj = gui.get_object("label-tirarcom-nombre-pnj")
            label_dado_pj1 = gui.get_object("label-tirarcom-dado-pj1")
            label_dado_pnj = gui.get_object("label-tirarcom-dado-pnj")

            label_resultado = gui.get_object("label-resultcom-combate")
            label_resultado_pj1 = gui.get_object("label-resultcom-combate-pj1")
            label_resultado_pnj = gui.get_object("label-resultcom-combate-pnj")

            label_tirada.set_text(txt_tirada)
            label_tirada_pj1.set_text(txt_tirada_pj1)
            label_tirada_pnj.set_text(txt_tirada_pnj)
            label_dado_pj1.set_text(str(pj1_dado))
            label_dado_pnj.set_text(str(pnj_dado))

            label_resultado.set_text(txt_resultado)
            label_resultado_pj1.set_text(txt_resultado_pj1)
            label_resultado_pnj.set_text(txt_resultado_pnj)

            # recargar spinners con hp
            hppj_combate = gui.get_object("spin-hppj-combate")
            hppnj_combate = gui.get_object("spin-hppnj-combate")

            id_pj = gui.id_pj_ataca
            id_pnj = gui.id_pj_defiende

            if not gui.ataca_pj:
                id_pj = gui.id_pj_defiende
                id_pnj = gui.id_pj_ataca

            pj = con.get_personaje(id_pj)
            pnj = con.get_personaje(id_pnj)

            hppj_combate.set_value(pj.hp)
            hppnj_combate.set_value(pnj.hp)

            # actualizar hp en pantalla de jugador
            pjmodel = con.get_personaje(id_pj)
            pnjmodel = con.get_personaje(id_pnj)
            nombrepj_hp = '{} ({})'.format(nombre_pj, pjmodel.hp)
            nombrepnj_hp = '{} ({})'.format(nombre_pnj, pnjmodel.hp)
            label_nombre_pj1.set_text(nombrepj_hp)
            label_nombre_pnj.set_text(nombrepnj_hp)

            # desactivar botón tirar
            btirarcom = gui.get_object("button-tirarcomb-combate")
            btirarcom.set_sensitive(False)
            btirarcom.connect("clicked", Handler.voidCallback)

            # resetear pj con iniciativa
            gui.id_pj_ataca    = None
            gui.id_pj_defiende = None
            gui.ataca_pj       = None

    @classmethod
    def borrarIniciativa(cls):
        gui, con = get_utils()
        # borrar texto en los labels
        label_tirada = gui.get_object("label-tirarini-combate")
        label_tirada_pj1 = gui.get_object("label-tirarini-combate-pj1")
        label_tirada_pnj = gui.get_object("label-tirarini-combate-pnj")
        label_nombre_pj1 = gui.get_object("label-tirarini-nombre-pj1")
        label_nombre_pnj = gui.get_object("label-tirarini-nombre-pnj")
        label_dado_pj1 = gui.get_object("label-tirarini-dado-pj1")
        label_dado_pnj = gui.get_object("label-tirarini-dado-pnj")

        label_resultado = gui.get_object("label-resultini-combate")
        label_resultado_pj1 = gui.get_object("label-resultini-combate-pj1")
        label_resultado_pnj = gui.get_object("label-resultini-combate-pnj")

        label_tirada.set_text('')
        label_tirada_pj1.set_text('')
        label_tirada_pnj.set_text('')
        label_nombre_pj1.set_text('')
        label_nombre_pnj.set_text('')
        label_dado_pj1.set_text('')
        label_dado_pnj.set_text('')

        label_resultado.set_text('')
        label_resultado_pj1.set_text('')
        label_resultado_pnj.set_text('')

        # resetear spinners
        spin_bonuspj = gui.get_object("spin-bonusinipj-combate")
        spin_bonuspnj = gui.get_object("spin-bonusinipnj-combate")
        spin_bonuspj.set_value(0)
        spin_bonuspnj.set_value(0)

    def onBorrarCombate(self, *args):
        gui, con = get_utils()
        # borrar texto en los labels
        label_tirada = gui.get_object("label-tirarcom-combate")
        label_tirada_pj1 = gui.get_object("label-tirarcom-combate-pj1")
        label_tirada_pnj = gui.get_object("label-tirarcom-combate-pnj")
        label_nombre_pj1 = gui.get_object("label-tirarcom-nombre-pj1")
        label_nombre_pnj = gui.get_object("label-tirarcom-nombre-pnj")
        label_dado_pj1 = gui.get_object("label-tirarcom-dado-pj1")
        label_dado_pnj = gui.get_object("label-tirarcom-dado-pnj")

        label_resultado = gui.get_object("label-resultcom-combate")
        label_resultado_pj1 = gui.get_object("label-resultcom-combate-pj1")
        label_resultado_pnj = gui.get_object("label-resultcom-combate-pnj")

        label_tirada.set_text('')
        label_tirada_pj1.set_text('')
        label_tirada_pnj.set_text('')
        label_nombre_pj1.set_text('')
        label_nombre_pnj.set_text('')
        label_dado_pj1.set_text('')
        label_dado_pnj.set_text('')

        label_resultado.set_text('')
        label_resultado_pj1.set_text('')
        label_resultado_pnj.set_text('')

        # resetear spinners
        spin_bonuspj = gui.get_object("spin-bonuscombpj-combate")
        spin_bonuspnj = gui.get_object("spin-bonuscombpnj-combate")
        spin_bonuspj.set_value(0)
        spin_bonuspnj.set_value(0)

        # deshabilitar botones de combate
        gui.connect_combat_buttons(False)

        # borrar iniciativa
        Handler.borrarIniciativa()

    def onDisplayPjStat(self, *args):
        gui, con = get_utils()
        id_personaje = args[0]['id_personaje']
        pj = con.get_personaje(id_personaje)

        pjs_dict = gui._stats_pjs
        list_personaje = gui.get_object("stats-list-pjs")

        if not pj.is_pj:
            list_personaje = gui.get_object("stats-list-pnjs")

        refrescar_personajes = False
        add_row = self.get_active()

        # en caso de marcar el check
        if add_row:
            # si no esta en el diccionario, pintar y añadir
            if not pj.id in pjs_dict:
                # crear row
                row = Gtk.ListBoxRow()
                hbox = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=5)
                hbox.set_homogeneous(True)
                row.add(hbox)

                txt_nombre = pj.stats_str()
                label_nombre = Gtk.Label(label=txt_nombre, xalign=0)

                # add style if available
                if gui._stats_label_attrs:
                    label_nombre.set_attributes(gui._stats_label_attrs.copy())

                hbox.pack_start(label_nombre, True, True, 0)

                txt_stats = pj.listapj_stats()
                label_stats = Gtk.Label(label=txt_stats, xalign=0)

                # add style if available
                if gui._stats_label_attrs:
                    label_stats.set_attributes(gui._stats_label_attrs.copy())

                hbox.pack_start(label_stats, True, True, 0)

                # añadir a dict
                pjs_dict[pj.id] = {
                    'check': self,
                    'row': row,
                }

                refrescar_personajes = True
        else: # en caso de desmarcarlo
            if pj.id in pjs_dict:
                del pjs_dict[pj.id]
                refrescar_personajes = True

        if refrescar_personajes:
            gui.refrescar_pantalla_stats()


    ## COMBAT HANDLERS ##
    def onIniciarCombate(self, *args):
        gui, con = get_utils()
        if not gui.partida:
            return

        # Gather selected combatants from checkboxes
        selected_ids = []
        for row in gui.combat_list.get_children():
            hbox = row.get_children()[0]
            cb = hbox.get_children()[0]
            if isinstance(cb, Gtk.CheckButton) and cb.get_active():
                selected_ids.append(cb.pj_id)

        if not selected_ids:
            gui.combat_log("No hay combatientes seleccionados")
            return

        gui.combat_manager = con.init_combat(selected_ids)
        gui.refresh_combat_tab()
        gui.set_combat_action_sensitive(True)
        gui.lbl_combat_status.set_label("¡Combate iniciado!")

    def onAddAllPnjs(self, *args):
        gui, con = get_utils()
        for row in gui.combat_list.get_children():
            hbox = row.get_children()[0]
            cb = hbox.get_children()[0]
            if isinstance(cb, Gtk.CheckButton) and not cb.pj_is_pj:
                cb.set_active(True)

    def onSaltarTurno(self, *args):
        gui, con = get_utils()
        mgr = gui.combat_manager
        if not mgr or not mgr.active:
            return

        mgr.skip_turn()
        mgr.next_turn()
        gui.refresh_combat_tab()

    def onSiguienteTurno(self, *args):
        gui, con = get_utils()
        mgr = gui.combat_manager
        if not mgr or not mgr.active:
            return

        mgr.next_turn()
        gui.refresh_combat_tab()

    def onFinalizarCombate(self, *args):
        gui, con = get_utils()
        mgr = gui.combat_manager
        if mgr and mgr.active:
            con.apply_combat_hp(mgr)
            gui.combat_log(f"--- Combate finalizado ---")
        gui.combat_manager = None
        gui.set_combat_action_sensitive(False)
        gui.lbl_ronda.set_label("Ronda: 0")
        gui.lbl_combat_status.set_label(
            "Selecciona combatientes y pulsa Iniciar")
        gui.lbl_turno_actual.set_label("")
        gui.lbl_combate_result.set_label("")
        gui.combat_log_buffer.set_text("")
        gui.load_combat_list()
        gui.refresh_combat_window()

    def onCambiarBando(self, widget):
        gui, con = get_utils()
        mgr = gui.combat_manager
        if not mgr or not mgr.active:
            return

        pid = widget.pid
        combatant = mgr._get_combatant(pid)
        if not combatant:
            return

        new_team = 'enemigos' if combatant.team == 'aliados' else 'aliados'
        mgr.change_team(pid, new_team)
        gui.refresh_combat_tab()
        gui.refresh_combat_window()

    def onDeclararAtaque(self, *args):
        gui, con = get_utils()
        mgr = gui.combat_manager
        if not mgr or not mgr.active:
            return

        current = mgr.get_current_combatant()
        if not current:
            return

        # Get selected target
        target_iter = gui.combo_objetivo.get_active_id()
        if not target_iter:
            return
        defender_id = int(target_iter)

        # Get selected weapon
        weapon_id_str = gui.combo_arma.get_active_id()
        weapon = None
        if weapon_id_str and weapon_id_str != "-1":
            for w in current.attack_weapons:
                if str(w['id']) == weapon_id_str:
                    weapon = w
                    break

        magic = gui.check_magia_combate.get_active()
        distance = gui.check_distancia_combate.get_active()
        bonus_atk = gui.spin_bonus_atk.get_value_as_int()
        bonus_def = gui.spin_bonus_def.get_value_as_int()

        mgr.declare_attack(
            current.player_id, defender_id,
            weapon=weapon, magic=magic, distance=distance,
            bonus_atk=bonus_atk, bonus_def=bonus_def,
        )
        gui.refresh_combat_tab()

    def onResolverAtaque(self, *args):
        gui, con = get_utils()
        mgr = gui.combat_manager
        if not mgr or not mgr.active:
            return

        result = mgr.resolve_attack()
        if not result:
            return

        # Store for combat_window
        gui.last_combat_result = result

        # Persist HP to DB
        con.apply_combat_hp(mgr)

        gui.lbl_combate_result.set_label(
            f"🎲 ATQ {result['attacker_val']} vs "
            f"DEF {result['defender_val']}\n"
            f"→ {result['log_msg']}")

        # Advance to next combatant
        mgr.next_turn()
        gui.refresh_combat_tab()

        # Reset buttons for next turn
        gui.bt_declarar_ataque.set_sensitive(True)
        gui.bt_resolver_ataque.set_sensitive(False)

    def voidCallback(self, *args):
        pass


def run_gui(test=False, db_instance=None):
    gui = GnGGladeGui.get_instance(test=test, db_instance=db_instance)
    gui = gui.run()

    return gui

if __name__ == '__main__':
    run_gui()
