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
from kivy.config import Config

# AddNew = 'AddNew'
# ViewRec = 'ViewRec'

Config.set('graphics', 'height', '720')
Config.set('graphics', 'width', '1280')
Config.set('graphics', 'minimum_width', '1280')
Config.set('graphics', 'minimum_height', '720')


class AddNewRecipe(Screen):  

    def addRecipe(self, name, serving, site, prep, cook, ingred, instruc):
        store = JsonStore('recipes.json')
        store.put(name,
                servings=serving,
                url=site,
                preptime=prep,
                cooktime=cook,
                ingredients=ingred,
                instructions=instruc)


class recipeButton(Button):
     
     def __init__(self, name=None, serving=None, site=None, prep=None, cook=None, ingred=None, instruc=None, **kwargs):
        super(recipeButton, self).__init__(**kwargs)
        self.name = name
        self.serving = serving
        self.site = site
        self.prep = prep
        self.cook = cook
        self.ingred = ingred
        self.instruc = instruc
        self.text = name
    

class ViewRecipes(Screen):
    
    def generateWidgets(self):
        store = JsonStore('recipes.json')
        main = BoxLayout(orientation='vertical', pos_hint={'top': 1})
        for r in store:
            new = recipeButton(r, store.get(r)['servings'], store.get(r)['url'], store.get(r)['preptime'], store.get(r)['cooktime'], store.get(r)['ingredients'], store.get(r)['instructions'])
            main.add_widget(new)
        self.add_widget(main)


class RootWidget(BoxLayout):
    clickedButColor = (.3, 0, .8, 1)
    defaultButColor = (1, 1, 1, 1)

    def __init__(self, **kwargs):
        super(RootWidget, self).__init__(**kwargs)
        self.currentBut = self.ids.EnterNewBut


class VanillaApp(App):

    def build(self):
        return RootWidget()


if __name__ == '__main__':
    VanillaApp().run()
