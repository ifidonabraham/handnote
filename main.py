import os
import sys
from functools import lru_cache

from kivy.config import Config

PHONE_PREVIEW = "--phone" in sys.argv or os.environ.get("HANDNOTE_PHONE_PREVIEW") == "1"
if PHONE_PREVIEW:
    Config.set("graphics", "width", "390")
    Config.set("graphics", "height", "844")
    Config.set("graphics", "resizable", "0")

from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.widget import Widget
from kivy.properties import ListProperty, StringProperty, NumericProperty
from kivy.graphics import Color, Line
from kivy.uix.textinput import TextInput
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.scrollview import ScrollView
from kivy.clock import Clock
from kivy.uix.popup import Popup
from kivy.uix.spinner import Spinner
from kivy.uix.slider import Slider
from kivy.uix.checkbox import CheckBox
from kivy.uix.anchorlayout import AnchorLayout
from kivy.core.window import Window
from kivy.uix.floatlayout import FloatLayout
import json

# Suggestions / dictionary
import nltk
from nltk.corpus import wordnet as wn
from wordfreq import top_n_list

# Optional: voice input (stubbed if missing)
try:
    from vosk import Model, KaldiRecognizer
    import json, pyaudio  # pyaudio may be replaced on Android
    VOSK_AVAILABLE = True
except Exception:
    VOSK_AVAILABLE = False


# ---------------------------
# Utilities
# ---------------------------
class TrieNode:
    __slots__ = ("children", "is_word")
    def __init__(self):
        self.children = {}
        self.is_word = False

class Trie:
    def __init__(self):
        self.root = TrieNode()

    def insert(self, word: str):
        node = self.root
        for ch in word.lower():
            if ch not in node.children:
                node.children[ch] = TrieNode()
            node = node.children[ch]
        node.is_word = True

    def suggest(self, prefix: str, k: int = 8):
        prefix = prefix.lower()
        node = self.root
        for ch in prefix:
            if ch not in node.children:
                return []
            node = node.children[ch]
        results = []
        path = list(prefix)

        def dfs(n: TrieNode):
            nonlocal results
            if len(results) >= k:
                return
            if n.is_word:
                results.append(''.join(path))
            for ch, child in n.children.items():
                path.append(ch)
                dfs(child)
                path.pop()
        dfs(node)
        return results


@lru_cache(maxsize=1)
def load_trie():
    trie = Trie()
    # Use ~50k common words for speed (adjust as needed)
    try:
        # try keyword-style first (older/newer compat)
        words_iter = top_n_list("en", n_top=50000)
    except TypeError:
        # fallback to positional argument if the keyword isn't supported
        words_iter = top_n_list("en", 50000)
    for w in words_iter:
        trie.insert(w)
    # Optional: add custom terms
    extra_path = os.path.join(os.path.dirname(__file__), 'data', 'words.txt')
    if os.path.exists(extra_path):
        with open(extra_path, 'r', encoding='utf-8') as f:
            for line in f:
                w = line.strip()
                if w:
                    trie.insert(w)
    return trie


def get_definition(headword: str, max_senses: int = 2):
    defs = []
    for syn in wn.synsets(headword)[:max_senses]:
        d = syn.definition()
        defs.append(f"• {d}")
    if not defs:
        return "No definition found (try internet/Wiktionary later)."
    return "\n".join(defs)


def generate_note(prompt: str) -> str:
    # Placeholder expansion. Replace with LLM later.
    outline = [
        f"Topic: {prompt}",
        "1) Definition",
        "2) Key principles",
        "3) Important formulas / examples",
        "4) Real‑world applications",
        "5) Summary",
    ]
    return "\n".join(outline)


# ---------------------------
# UI: Ruled page + drawing
# ---------------------------
class RuledPage(Widget):
    line_color = ListProperty([0.3, 0.3, 0.3, 0.2])
    stroke_color = ListProperty([1, 1, 1, 1])
    page_color = ListProperty([1, 1, 0.95, 1])   # background (off-white by default)
    margin = NumericProperty(12)
    line_gap = NumericProperty(28)

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.strokes = []  # list of lists of points
        with self.canvas:
            Color(*self.page_color)
            # initial rectangle will be redrawn on resize
            self._bg_rect = None
        self.bind(size=self.redraw_lines, pos=self.redraw_lines, page_color=self._update_bg)
        self._update_bg()

    def _update_bg(self, *a):
        # draw page background rectangle
        self.canvas.before.clear()
        with self.canvas.before:
            Color(*self.page_color)
            from kivy.graphics import Rectangle
            Rectangle(pos=self.pos, size=self.size)
        # lines will be drawn by redraw_lines
        self.redraw_lines()

    def redraw_lines(self, *args):
        # Redraw ruled lines in the background (respecting margin)
        self.canvas.after.clear()
        with self.canvas.after:
            Color(*self.line_color)
            y = self.top - self.line_gap - self.margin
            left = self.x + self.margin
            right = self.right - self.margin
            while y > self.y + self.margin:
                Line(points=[left, y, right, y], width=1)
                y -= self.line_gap


class SuggestionBar(BoxLayout):
    current_prefix = StringProperty("")
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.orientation = 'horizontal'
        self.spacing = 8
        self.padding = (0, 0)
        self.buttons = []
        self.size_hint_y = None
        self.height = 44
        self.pos_hint = {"center_y": 0.5}

    def show_suggestions(self, prefix: str):
        self.current_prefix = prefix
        self.clear_widgets()
        if not prefix:
            return
        trie = load_trie()
        for w in trie.suggest(prefix, k=6):
            btn = Button(
                text=w,
                size_hint=(None, 1),
                width=max(88, 12 * len(w)),
                background_normal='',
                background_color=(0.16, 0.16, 0.2, 1),
                color=(1, 1, 1, 1),
            )
            btn.bind(on_release=lambda b, t=w: self._choose(t))
            self.add_widget(btn)
            self.buttons.append(btn)

    def _choose(self, word):
        # call owner (if set) or parent to handle selection
        target = getattr(self, 'owner', None) or self.parent
        if hasattr(target, 'on_suggestion'):
            target.on_suggestion(word)


class SettingsPopup(Popup):
    def __init__(self, note_area: 'NoteArea', **kwargs):
        super().__init__(title='Settings', size_hint=(0.9, 0.6), **kwargs)
        self.note_area = note_area
        box = BoxLayout(orientation='vertical', spacing=8, padding=8)

        # Theme spinner
        themes = ['Light', 'Sepia', 'Dark']
        self.theme_spinner = Spinner(text='Light', values=themes, size_hint_y=None, height=40)
        box.add_widget(Label(text='Theme'))
        box.add_widget(self.theme_spinner)

        # Line spacing slider
        self.line_slider = Slider(min=18, max=48, value=self.note_area.page.line_gap, size_hint_y=None, height=40)
        box.add_widget(Label(text='Line spacing'))
        box.add_widget(self.line_slider)

        # Suggestion count
        self.sugg_slider = Slider(min=2, max=12, value=self.note_area.suggest_bar.suggestion_count, size_hint_y=None, height=40)
        box.add_widget(Label(text='Suggestion count'))
        box.add_widget(self.sugg_slider)

        # Font size (affects drawn words)
        self.font_slider = Slider(min=10, max=28, value=self.note_area.font_size, size_hint_y=None, height=40)
        box.add_widget(Label(text='Font size (fill-to-lines)'))
        box.add_widget(self.font_slider)

        # Save / Cancel buttons
        btn_row = BoxLayout(size_hint_y=None, height=40, spacing=8)
        btn_row.add_widget(Button(text='Apply', on_release=self.apply))
        btn_row.add_widget(Button(text='Close', on_release=lambda *_: self.dismiss()))
        box.add_widget(btn_row)

        self.content = box
        self.load_settings()

    def load_settings(self):
        try:
            path = os.path.join(os.path.dirname(__file__), 'data', 'settings.json')
            if os.path.exists(path):
                with open(path, 'r', encoding='utf-8') as f:
                    s = json.load(f)
                self.theme_spinner.text = s.get('theme', self.theme_spinner.text)
                self.line_slider.value = s.get('line_gap', self.line_slider.value)
                self.sugg_slider.value = s.get('suggestion_count', self.sugg_slider.value)
                self.font_slider.value = s.get('font_size', self.font_slider.value)
        except Exception:
            pass

    def apply(self, *a):
        theme = self.theme_spinner.text
        line_gap = int(self.line_slider.value)
        suggestion_count = int(self.sugg_slider.value)
        font_size = int(self.font_slider.value)

        # apply theme presets
        if theme == 'Light':
            page_color = [1, 1, 0.98, 1]
            line_color = [0.25, 0.25, 0.25, 0.25]
            stroke_color = [0, 0, 0, 1]
        elif theme == 'Sepia':
            page_color = [0.97, 0.93, 0.86, 1]
            line_color = [0.36, 0.28, 0.18, 0.25]
            stroke_color = [0.06, 0.03, 0.0, 1]
        else:  # Dark
            page_color = [0.06, 0.06, 0.07, 1]
            line_color = [0.35, 0.35, 0.37, 0.25]
            stroke_color = [1, 1, 1, 1]

        # update note area
        self.note_area.page.page_color = page_color
        self.note_area.page.line_color = line_color
        self.note_area.page.stroke_color = stroke_color
        self.note_area.page.line_gap = line_gap
        self.note_area.suggest_bar.suggestion_count = suggestion_count
        self.note_area.font_size = font_size

        # persist
        try:
            path = os.path.join(os.path.dirname(__file__), 'data')
            os.makedirs(path, exist_ok=True)
            with open(os.path.join(path, 'settings.json'), 'w', encoding='utf-8') as f:
                json.dump({
                    'theme': theme,
                    'line_gap': line_gap,
                    'suggestion_count': suggestion_count,
                    'font_size': font_size
                }, f, indent=2)
        except Exception:
            pass
        self.dismiss()


# ---------------------------
# UI: Note taking area
# ---------------------------
class NoteArea(BoxLayout):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.orientation = 'vertical'
        self.spacing = 8
        self.padding = (0, 0)

        if PHONE_PREVIEW:
            self.size_hint = (1, 1)

        self.page = RuledPage(size_hint=(1, 1))

        # App bar
        app_bar = BoxLayout(orientation='horizontal', size_hint_y=None, height=56, spacing=10, padding=(6, 0))
        title_box = BoxLayout(orientation='vertical', size_hint_x=0.55)
        title_box.add_widget(Label(text='HandNote', bold=True, font_size='20sp', halign='left', valign='middle', color=(1, 1, 1, 1)))
        subtitle = 'Phone preview' if PHONE_PREVIEW else 'Quick notes and study help'
        title_box.add_widget(Label(text=subtitle, font_size='11sp', color=(0.72, 0.74, 0.78, 1), halign='left', valign='middle'))
        app_bar.add_widget(title_box)

        self.suggest_bar = SuggestionBar()
        self.suggest_bar.owner = self
        app_bar.add_widget(self.suggest_bar)

        menu_btn = Button(text='Menu', size_hint_x=None, width=76, background_normal='', background_color=(0.24, 0.52, 0.92, 1), color=(1, 1, 1, 1))
        menu_popup = Popup(title='Menu', size_hint=(0.84, 0.6))

        def _open_menu(*a):
            content = BoxLayout(orientation='vertical', spacing=8, padding=8)
            for label, callback in (
                ('Fill to Lines', self.fill_to_lines),
                ('Define first word', self.define_first_word),
                ('Mic (stub)', self.voice_input),
                ('Chatbot: expand', self.expand_note),
                ('Settings', lambda: SettingsPopup(self).open()),
            ):
                content.add_widget(Button(text=label, size_hint_y=None, height=44, on_release=lambda *_ , cb=callback: (cb(), menu_popup.dismiss())))
            menu_popup.content = content
            menu_popup.open()

        menu_btn.bind(on_release=_open_menu)
        app_bar.add_widget(menu_btn)
        self.add_widget(app_bar)

        # Main editor card
        editor_card = BoxLayout(orientation='vertical', size_hint_y=1, padding=(0, 0), spacing=0)
        editor_wrap = FloatLayout(size_hint_y=1)
        self.page.bind(size=lambda *_: self._update_editor_padding())
        editor_wrap.add_widget(self.page)

        self.editor = TextInput(
            text='',
            hint_text='Write your note here…',
            multiline=True,
            size_hint=(1, 1),
            background_normal='',
            background_active='',
            background_color=(1, 1, 1, 0.02),
            foreground_color=(0.95, 0.96, 0.98, 1),
            cursor_color=(0.95, 0.96, 0.98, 1),
            padding=(18, 20),
            font_size='18sp',
        )
        self.editor.bind(text=self.on_editor_text)
        editor_wrap.add_widget(self.editor)
        editor_card.add_widget(editor_wrap)

        action_row = BoxLayout(orientation='horizontal', size_hint_y=None, height=52, spacing=8, padding=(0, 8))
        for label, callback, color in (
            ('Fill', self.fill_to_lines, (0.24, 0.52, 0.92, 1)),
            ('Define', self.define_first_word, (0.17, 0.62, 0.42, 1)),
            ('Expand', self.expand_note, (0.6, 0.36, 0.92, 1)),
        ):
            action_row.add_widget(Button(text=label, background_normal='', background_color=color, color=(1, 1, 1, 1), on_release=lambda *_ , cb=callback: cb()))

        editor_card.add_widget(action_row)
        self.add_widget(editor_card)

        self.def_label = Label(text='Start typing to see definitions.', size_hint_y=None, height=28, color=(0.68, 0.7, 0.76, 1), font_size='11sp')
        self.add_widget(self.def_label)

    def _update_editor_padding(self):
        if not hasattr(self, 'editor'):
            return
        self.editor.padding = (18, 22)

    def on_editor_text(self, instance, value):
        prefix = value.split()[-1] if value.strip() else ""
        if prefix and prefix.isalpha():
            self.suggest_bar.show_suggestions(prefix)
        else:
            self.suggest_bar.show_suggestions("")
        self.def_label.text = f"{len(value.split())} words"

    def on_suggestion(self, word):
        txt = self.editor.text
        if not txt:
            self.editor.text = word + ' '
            return
        parts = txt.rstrip().split(' ')
        if parts:
            parts[-1] = word
            updated = ' '.join(parts) + ' '
            self.editor.text = updated

    def define_first_word(self):
        paragraphs = [p for p in self.editor.text.split('\n') if p.strip()]
        if not paragraphs:
            self.def_label.text = "No text to define."
            return
        first = paragraphs[-1].split()[0]
        self.def_label.text = f"{first}: {get_definition(first).splitlines()[0]}"

    def expand_note(self):
        seed = self.editor.text.strip().split('\n')[-1][:80] if self.editor.text.strip() else "study skills"
        self.editor.text += "\n\n" + generate_note(seed)

    def voice_input(self):
        self.def_label.text = "Voice input not configured."

    def fill_to_lines(self):
        self.def_label.text = "Rendering text onto ruled lines..."
        self.page.canvas.after.clear()
        text = self.editor.text
        if not text.strip():
            return
        words = text.split()
        margin = getattr(self.page, 'margin', 12)
        x_start = self.page.x + margin
        max_w = self.page.width - margin * 2
        from kivy.core.text import Label as CoreLabel
        from kivy.graphics import Rectangle, Color
        y = self.page.top - self.page.line_gap - margin
        line_w = 0
        with self.page.canvas.after:
            Color(0, 0, 0, 1)
        for w in words:
            lab = CoreLabel(text=w, font_size=self.font_size)
            lab.refresh()
            tw, th = lab.texture.size
            if line_w + tw > max_w:
                # next line: move down by line_gap
                y -= self.page.line_gap
                line_w = 0
                # if below page bottom, stop drawing
                if y < self.page.y + margin:
                    break
            with self.page.canvas.after:
                Rectangle(texture=lab.texture, pos=(x_start + line_w, y - (th / 2)), size=lab.texture.size)
            line_w += tw + 8

class HandNoteApp(App):
    def build(self):
        # Ensure NLTK data is present
        try:
            nltk.data.find('corpora/wordnet')
        except LookupError:
            nltk.download('wordnet'); nltk.download('omw-1.4')
        Window.clearcolor = (0.08, 0.09, 0.12, 1)
        root = BoxLayout(orientation='vertical', padding=(0, 0), spacing=0)
        root.add_widget(NoteArea())
        return root


if __name__ == '__main__':
    HandNoteApp().run()
