import os
from configuracion import ICONS_DIR, ASSETS_DIR


def icon_path(filename):
    return os.path.join(ICONS_DIR, filename)


def stylesheet_path(filename="estilos.qss"):
    return os.path.join(ASSETS_DIR, filename)
