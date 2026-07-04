from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.scrollview import ScrollView
from kivy.uix.popup import Popup

class MainLayout(BoxLayout):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.orientation = 'vertical'
        self.add_widget(Label(text='HandNote', size_hint_y=None, height=40))
        
        self.input_area = TextInput(hint_text='Type your notes here...', multiline=True)
        self.add_widget(self.input_area)

        self.button_layout = BoxLayout(size_hint_y=None, height=40)
        self.add_widget(self.button_layout)

        self.save_button = Button(text='Save')
        self.button_layout.add_widget(self.save_button)

        self.clear_button = Button(text='Clear')
        self.button_layout.add_widget(self.clear_button)

        self.scroll_view = ScrollView()
        self.add_widget(self.scroll_view)

        self.note_display = Label(size_hint_y=None)
        self.note_display.bind(texture_size=self.note_display.setter('size'))
        self.scroll_view.add_widget(self.note_display)

class HandNoteUI:
    def __init__(self):
        self.main_layout = MainLayout()

    def show_popup(self, title, message):
        popup = Popup(title=title, content=Label(text=message), size_hint=(0.8, 0.4))
        popup.open()