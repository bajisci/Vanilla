from kivy.app import App
from kivy.uix.widget import Widget
from kivy.uix.button import Button
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.textinput import TextInput
from kivy.uix.label import Label
from kivy.graphics import Color
from kivy.storage.jsonstore import JsonStore


class RootWidget(BoxLayout):
    pass


class VanillaApp(App):
    def build(self):
        return RootWidget()
    

if __name__ == '__main__':
    VanillaApp().run()
