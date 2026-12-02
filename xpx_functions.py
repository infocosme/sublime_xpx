"""
XPX — sous-menu « Show Function » du clic droit.

Dans un fichier XPX, le clic droit propose le sous-menu « Show Function » :
la liste de toutes les fonctions définies dans le fichier
(<function name="...">), dans leur ordre d'apparition. Un clic sur un nom
affiche la définition au centre de l'écran et y place le curseur
(Alt+- pour revenir à l'endroit précédent).

Les définitions sont lues dans la syntaxe (scope entity.name.function.xpx) :
les fonctions en commentaire <!-- --> ne sont pas listées.

Fonctionnement (comme dans la v1.4.1) : juste avant l'ouverture du menu
contextuel, le sous-menu est écrit dans le cache de Sublime Text
(<Cache>/XPX/Context.sublime-menu), qui complète le menu du package.
S'il n'y a aucune fonction (fichier non XPX ou sans définition), le menu
écrit est vide : « Show Function » n'apparaît pas.
Le fichier n'est réécrit que si son contenu change.
"""
import json
import os

import sublime
import sublime_plugin

SELECTOR = 'entity.name.function.xpx'
MAX_CAPTION = 64      # longueur maximale d'un nom dans le menu


def function_regions(view):
    """Régions des noms de fonctions définies dans la vue, dans l'ordre."""
    if view is None or not view.match_selector(0, 'text.html.xpx'):
        return []
    return view.find_by_selector(SELECTOR)


def _caption(name):
    if len(name) > MAX_CAPTION:
        return name[:MAX_CAPTION] + '…'
    return name


def _menu_path():
    return os.path.join(sublime.cache_path(), 'XPX', 'Context.sublime-menu')


def _write_menu(menu):
    """Écrit le menu dans le cache, seulement s'il a changé."""
    path = _menu_path()
    text = json.dumps(menu, ensure_ascii=False, indent='\t')
    try:
        with open(path, encoding='utf-8') as f:
            if f.read() == text:
                return
    except OSError:
        pass
    try:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, 'w', encoding='utf-8') as f:
            f.write(text)
    except OSError as e:
        print('XPX : écriture du menu « Show Function » impossible :', e)


def _push_jump(view):
    """Mémorise la position courante pour Alt+- (jump_back)."""
    try:
        from Default.history_list import get_jump_history_for_view
        get_jump_history_for_view(view).push_selection(view)
    except Exception:
        pass


def plugin_unloaded():
    # Package désactivé ou supprimé : plus de sous-menu orphelin.
    _write_menu([])


class XpxShowFunctionListener(sublime_plugin.EventListener):

    def on_text_command(self, view, command, args):
        if command != 'context_menu':
            return None
        names = [view.substr(r) for r in function_regions(view)]
        if names:
            menu = [{
                'caption': 'Show Function',
                'children': [
                    {
                        'caption': _caption(name),
                        'command': 'xpx_show_function',
                        'args': {'index': i},
                    }
                    for i, name in enumerate(names)
                ],
            }]
        else:
            menu = []
        _write_menu(menu)
        return None


class XpxShowFunctionCommand(sublime_plugin.TextCommand):

    def _region(self, index):
        regions = function_regions(self.view)
        if index is not None and 0 <= index < len(regions):
            return regions[index]
        return None

    def is_enabled(self, index=None):
        return self._region(index) is not None

    def run(self, edit, index=None):
        region = self._region(index)
        if region is None:
            return
        view = self.view
        _push_jump(view)
        view.sel().clear()
        view.sel().add(region)
        view.show_at_center(region)
        _push_jump(view)
