# Goblins and Grutas Manager

Gestor de escritorio para partidas del juego de rol de mesa [Goblins and Grutas](http://goblinsygrutas.blogspot.com/) (sistema d8).

## Requisitos

Sistema operativo Linux con GTK+3:

```bash
sudo apt install libgirepository1.0-dev python3-gi gobject-introspection gir1.2-gtk-3.0
pip install wheel peewee pygobject faker
```

## Uso

```bash
python3 gtkmain.py
```

La aplicación crea automáticamente la base de datos (`gng.db`) y aplica las migraciones necesarias al arrancar.

## Tests

```bash
# Todos los tests (requiere Xvfb en entornos sin display)
xvfb-run python3 -m unittest tests

# Tests por módulo
python3 -m unittest tests.core
python3 -m unittest tests.controller
python3 -m unittest tests.gtkgui.partida
```

## Empaquetado

Para generar un ejecutable de Windows con cx_Freeze:

```bash
python3 setup.py build
```
