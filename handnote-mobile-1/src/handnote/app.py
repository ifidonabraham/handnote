from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.button import Button

class HandNoteApp(App):
    def build(self):
        layout = BoxLayout(orientation='vertical', padding=10, spacing=10)
        
        self.input = TextInput(hint_text='Type here...', multiline=False)
        layout.add_widget(self.input)
        
        submit_btn = Button(text='Submit')
        submit_btn.bind(on_release=self.on_submit)
        layout.add_widget(submit_btn)
        
        self.output_label = Label(text='Output will be displayed here.')
        layout.add_widget(self.output_label)
        
        return layout

    def on_submit(self, instance):
        self.output_label.text = f'You entered: {self.input.text}'

if __name__ == '__main__':
    HandNoteApp().run()