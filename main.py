from kivy.app import App
from kivy.uix.widget import Widget
from kivy.uix.button import Button
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.textinput import TextInput
from kivy.uix.anchorlayout import AnchorLayout
from kivy.uix.label import Label
from kivy.graphics import Color
from kivy.storage.jsonstore import JsonStore
from kivy.uix.screenmanager import ScreenManager, Screen

# AddNew = 'AddNew'
# ViewRec = 'ViewRec'


class AddNewRecipe(Screen):
    store = JsonStore('recipes.json')

    def addRecipe(self, name, ingred, instruc):
        self.store.put(name, ingredients=ingred, instructions=instruc)


class ViewRecipes(Screen):
    pass



class RootWidget(BoxLayout):
    pass

    


class VanillaApp(App):
    def build(self):
        return RootWidget()


if __name__ == '__main__':
    VanillaApp().run()
