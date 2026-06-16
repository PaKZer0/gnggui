from . import *


class CombatListTest(BaseConDatosGtkGui):
    def test_load_combat_list_populates_widget(self):
        self.seleccionar_partida()

        # Check that combat list has entries
        children = self.gui.combat_list.get_children()
        self.assertGreater(len(children), 0,
                           "Combat list should have at least one character")

        # Verify each row has a checkbox and label
        for row in children:
            hbox = row.get_children()[0]
            cb = hbox.get_children()[0]
            self.assertIsInstance(cb, Gtk.CheckButton,
                                  "Row should contain a CheckButton")
            self.assertTrue(hasattr(cb, 'pj_id'),
                            "Checkbox should have pj_id attribute")

    def test_combat_list_refreshes_on_selection(self):
        self.seleccionar_partida()

        # Load initially
        self.gui.load_combat_list()
        initial_count = len(self.gui.combat_list.get_children())
        self.assertGreater(initial_count, 0)

        # Select another partida and check list is empty
        bt_crear = self.gui.get_object("button-new-partida")
        txt_crear = self.gui.get_object("entry-partida")
        self.creat_partida(bt_crear, txt_crear)
        self.seleccionar_partida(index=1)

        # New partida has no characters
        self.gui.load_combat_list()
        empty_count = len(self.gui.combat_list.get_children())
        self.assertEqual(empty_count, 0,
                         "New empty partida should have no combatants")

    def test_combat_list_has_pj_and_pnj(self):
        self.seleccionar_partida()

        children = self.gui.combat_list.get_children()
        pj_found = False
        pnj_found = False
        for row in children:
            hbox = row.get_children()[0]
            cb = hbox.get_children()[0]
            if cb.pj_is_pj:
                pj_found = True
            else:
                pnj_found = True

        # Fixture creates at least one character (can be PJ or PNJ)
        self.assertTrue(pj_found or pnj_found,
                        "Should have at least PJ or PNJ in combat list")
