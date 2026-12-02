"""
XPX — aide en ligne.

Commande « xpx_help » : ouvre le README du package (aide-mémoire en tête,
puis le détail de chaque fonction) dans un onglet en lecture seule, avec
la coloration Markdown. Si l'onglet d'aide est déjà ouvert, il est
simplement affiché.

Accès : Preferences › Package Settings › XPX › Aide (README)
        Ctrl+Maj+P › « XPX: Aide »
"""
import sublime
import sublime_plugin

RESOURCE = 'Packages/XPX/README.md'
TITLE = 'XPX — Aide'
MARKDOWN = 'Packages/Markdown/Markdown.sublime-syntax'


class XpxHelpCommand(sublime_plugin.WindowCommand):

    def run(self):
        window = self.window
        for view in window.views():
            if view.settings().get('xpx_help'):
                window.focus_view(view)
                return
        try:
            text = sublime.load_resource(RESOURCE).replace('\r\n', '\n')
        except Exception as e:
            sublime.error_message('XPX : aide introuvable ({}).'.format(e))
            return
        view = window.new_file()
        view.set_name(TITLE)
        view.set_scratch(True)
        view.settings().set('xpx_help', True)
        view.settings().set('word_wrap', True)
        try:
            view.assign_syntax(MARKDOWN)
        except Exception:
            pass
        view.run_command('append', {'characters': text})
        view.set_read_only(True)
        view.sel().clear()
        view.sel().add(sublime.Region(0, 0))
        view.set_viewport_position((0, 0), False)
