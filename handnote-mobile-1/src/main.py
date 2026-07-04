import os
from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from handnote.ui import NoteArea

class HandNoteApp(App):
    def build(self):
        return NoteArea()

if __name__ == '__main__':
    HandNoteApp().run()