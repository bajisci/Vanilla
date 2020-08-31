from kivy.app import App
from kivy.uix.widget import Widget
from kivy.uix.button import Button
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.textinput import TextInput
from kivy.uix.anchorlayout import AnchorLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.image import Image
from kivy.uix.label import Label
from kivy.uix.dropdown import DropDown
from kivy.uix.scrollview import ScrollView
from kivy.uix.spinner import Spinner, SpinnerOption
from kivy.graphics import Color
from kivy.metrics import dp
from kivy.storage.dictstore import DictStore
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.config import Config
from kivy.uix.popup import Popup
from kivy.properties import StringProperty
from kivy.properties import ObjectProperty
from kivy.properties import NumericProperty
from kivy.properties import BooleanProperty
from kivy.properties import ListProperty
from kivy.properties import DictProperty
from kivy.utils import get_color_from_hex
from validators import url as validate_url
from quantulum3.parser import parse as unitParse
from quantulum3.classes import Quantity
#from quantulum3 import Quantity, parser.parse as unitParse
from pint import UnitRegistry, Quantity
from datetime import datetime, timedelta
import urllib.request
import copy
from urllib.parse import urlparse
from html import unescape
from functools import partial
import scrape_schema_recipe
from recipe_scrapers import scrape_me
import os.path
import time

Config.set("input", "mouse", "mouse,multitouch_on_demand")
Config.set("graphics", "height", "720")
Config.set("graphics", "width", "1280")
Config.set("graphics", "minimum_width", "1280")
Config.set("graphics", "minimum_height", "720")
Config.write()

from kivy.core.window import Window

# Window.bind(on_cursor_enter=lambda *__: Window.show())


class AddNewRecipe(Screen):
    details = DictProperty()
    butt = ObjectProperty

    def addRecipe(self):
        app = App.get_running_app()
        viewRec = app.root.ids.sm.get_screen("ViewRec")

        if (
            "name" in self.details
            and self.ids.name.text != self.details["name"]
            and self.butt
        ):
            viewRec.deleteRecipe(self.butt)

        self.details["name"] = self.ids.name.text
        self.details["servings"] = self.ids.servings.text
        self.details["url"] = self.ids.url.text
        self.details["preptime"] = self.ids.prep.text
        self.details["cooktime"] = self.ids.cook.text
        self.details["totaltime"] = self.ids.total.text
        self.details["ingredients"] = self.ids.ingred.text.split("\n")
        self.details["instructions"] = self.ids.instruc.text
        self.details["date"] = datetime.now().strftime("%Y/%m/%d %H:%M:%S")

        self.ids.name.text = ""
        self.ids.servings.text = ""
        self.ids.ingred.text = ""
        self.ids.instruc.text = ""
        self.ids.prep.text = ""
        self.ids.cook.text = ""
        self.ids.url.text = ""

        store = DictStore("recipes.pickle")
        store.put(
            self.details["name"],
            servings=self.details["servings"],
            url=self.details["url"],
            preptime=self.details["preptime"],
            cooktime=self.details["cooktime"],
            totaltime=self.details["totaltime"],
            ingredients=self.details["ingredients"],
            instructions=self.details["instructions"],
            date=self.details["date"],
        )

        new = RecipeButton(self.details)
        self.details.clear()

        if not viewRec.hasButt:
            viewRec.hasButt = True
        viewRec.buttHolder.add_widget(new)

    def editRecipe(self, info, butt=None):
        self.butt = butt
        self.details = dict(info)
        self.ids.name.text = info["name"]
        self.ids.servings.text = info["servings"]
        self.ids.prep.text = info["preptime"]
        self.ids.cook.text = info["cooktime"]
        self.ids.total.text = info["totaltime"]
        self.ids.ingred.text = "\n".join(info["ingredients"])
        self.ids.instruc.text = info["instructions"]
        self.ids.url.text = info["url"]
        self.ids.userImage.source = "pictures/" + info["name"] + ".jpg"


class RecipeButton(Button):
    def __init__(self, info={}, **kwargs):
        super(RecipeButton, self).__init__(**kwargs)
        app = App.get_running_app()
        self.details = dict(info)
        self.ids.buttonLabel.text = self.details["name"]
        url = urlparse(self.details["url"])
        self.ids.webLabel.text = url.netloc.strip("www.")
        self.ids.recdateLab.text = self.details['date'].split()[:1][0]
        self.bind(on_press=app.root.ids.sm.get_screen("ViewSpec").receiveInfo)

        imagePath = "pictures/" + self.details["name"] + ".jpg"

        if os.path.exists(imagePath):
            self.ids.buttonImage.source = imagePath
        else:
            self.ids.buttonImage.source = app.noImage


class SpinnerOptions(SpinnerOption):
    def __init__(self, **kwargs):
        super(SpinnerOptions, self).__init__(**kwargs)
        app = App.get_running_app()
        self.background_normal = ""
        self.background_color = app.buttYellow
        self.color = app.black


class sortSpinner(Spinner):
    def __init__(self, **kwargs):
        super(sortSpinner, self).__init__(**kwargs)
        self.option_cls = SpinnerOptions


class ViewRecipes(Screen):
    notShownButtons = ListProperty()
    buttHolder = ObjectProperty()
    norecipes = ObjectProperty()
    _hasButt = BooleanProperty()

    @property
    def hasButt(self):
        return self._hasButt

    @hasButt.setter
    def hasButt(self, value):
        if value:  # a button was added, hide default
            self.norecipes.height = dp(0)
            self.norecipes.opacity = 0
        else:  # the last button is deleted
            self.norecipes.height = Window.height - self.ids.topLayout.height
            self.norecipes.opacity = 1
        self._hasButt = value

    def hide_widget(self, wid, dohide=True):
        if hasattr(wid, 'saved_attrs'):
            if not dohide:
                wid.height, wid.size_hint_y, wid.opacity, wid.disabled = wid.saved_attrs
                del wid.saved_attrs
        elif dohide:
            wid.saved_attrs = wid.height, wid.size_hint_y, wid.opacity, wid.disabled
            wid.height, wid.size_hint_y, wid.opacity, wid.disabled = 0, None, 0, True

    def generateButtons(self):
        start = time.time()
        self.buttHolder = self.ids.ScrollGrid
        self.norecipes = self.ids.norecipes
        self.hasButt = False
        store = DictStore("recipes.pickle")
        info = {}

        for r in store:
            if r:
                info = store.get(r)
                info["name"] = r
                new = RecipeButton(info)
                self.buttHolder.add_widget(new)
                self.hasButt = True

        print(f"time took is {time.time() - start}")

    def deleteRecipe(self, butt):
        store = DictStore("recipes.pickle")
        if store.exists(butt.details["name"]):
            store.delete(butt.details["name"])

        self.buttHolder.remove_widget(butt)

        # one child is recipe label, 0 for future proofing
        if len(self.buttHolder.children) <= 1:
            self.hasButt = False

    def sortButtons(self, value):

        key = ""
        way = False
        if value == "Name":
            key = "name"
        elif value == "Newest":
            key = "date"
            way = True
        elif value == "Oldest":
            key = "date"
        elif value == "URL Name":
            key = "url"

        if key:
            buttons = self.buttHolder.children[:]
            self.buttHolder.clear_widgets()
            buttons.sort(key=lambda x: x.details[key].lower(), reverse=way)
            for button in buttons:
                self.buttHolder.add_widget(button)

    def search(self, text):
        words = text.lower().split()

        for button in self.buttHolder.children:
            for word in words:
                allWordsFound = True
                if (
                    button.details["name"].lower().find(word) == -1
                    and button.details["ingredients"].lower().find(word) == -1
                ):
                    allWordsFound = False
                    break
            if allWordsFound:
                self.hide_widget(button, False)
            else:
                self.hide_widget(button, True)

    def restoreButtons(self):
        for button in self.buttHolder.children:
            self.hide_widget(button, False)


class Ingredient(Label):

    def __init__(self, unit, servings, text="", **kwargs):
        super(Ingredient, self).__init__(**kwargs)
        self.origIngredient = text
        quantities = unitParse(text)
        self.quant = copy.deepcopy(quantities[0])
        try:
            self.noUnitIngred = text[self.quant.span[1]:]
        except AttributeError:
            self.noUnitIngred = self.origIngredient

        self.updateUnit(unit)

    def updateUnit(self, unit):
        app = App.get_running_app()
        ViewSpec = app.root.ids.sm.get_screen("ViewSpec")

        value, newunit, converted = ViewSpec.convertUnits(self.quant)

        if converted:
            if not value % 1:
                value = int(value)
            else:
                value = round(value, 2)
            self.text = f"[ref=ingred]{value} {newunit}{self.noUnitIngred}[/ref]"
        else:
            self.text = f"[ref=ingred]{self.origIngredient}[/ref]"

    def updateAmount(self):
        pass

    def strike(self):
        self.strikethrough = not self.strikethrough
        if self.strikethrough:
            self.color = VanillaApp.grey
        else:
            self.color = VanillaApp.black


class ViewSpecific(Screen):
    details = DictProperty()
    theButton = ObjectProperty()
    servings = NumericProperty()
    _unit = StringProperty("Default")
    toMetric = DictProperty()
    toImperial = DictProperty()

    def __init__(self, **kwargs):
        super(ViewSpecific, self).__init__(**kwargs)
        # Volume to metric
        self.toMetric["teaspoon"] = (4.92892159, "ml")
        self.toMetric["tablespoon"] = (14.7867648, "ml")
        self.toMetric["tbsp"] = (14.7867648, "ml")
        self.toMetric["fluid ounce"] = (29.5735, "ml")
        self.toMetric["cup"] = (236.588, "ml")
        self.toMetric["pint"] = (473.176, "ml")
        self.toMetric["quart"] = (0.946353, "l")
        self.toMetric["qt"] = (0.946353, "l")
        self.toMetric["gallon"] = (3.78541, "l")

        # weight to metric
        self.toMetric["ounce"] = (28.34952, "g")
        self.toMetric["oz"] = (28.34952, "g")
        self.toMetric["pound-mass"] = (0.453592, "kg")
        self.toMetric["lb"] = (0.453592, "kg")

        # volume to US imperial
        self.toImperial["milliliter"] = (0.067628, "tbsp")
        self.toImperial["ml"] = (0.067628, "tbsp")
        self.toImperial["liter"] = (1.05669, "qt")
        self.toImperial["l"] = (1.05669, "qt")

        # weight to US imperial
        self.toImperial["gram"] = (0.03527396195, "oz")
        self.toImperial["g"] = (0.03527396195, "oz")
        self.toImperial["kilogram"] = (2.20462262185, "lb")
        self.toImperial["kg"] = (2.20462262185, "lb")

    @property
    def unit(self):
        return self._unit

    @unit.setter
    def unit(self, value):
        app = App.get_running_app()
        self.ids.default.background_color = app.offwhite
        self.ids.default.color = app.grey
        self.ids.us.background_color = app.offwhite
        self.ids.us.color = app.grey
        self.ids.metric.background_color = app.offwhite
        self.ids.metric.color = app.grey
        if value == "US":
            self.ids.us.background_color = app.blue
            self.ids.us.color = app.black
        elif value == "Default":
            self.ids.default.background_color = app.blue
            self.ids.default.color = app.black
        elif value == "Metric":
            self.ids.metric.background_color = app.blue
            self.ids.metric.color = app.black
        self._unit = value

    def convertUnits(self, quant):
        value = 0
        newunit = ""
        if (
            quant.unit.name == "dimensionless" or
            (self.unit == "US" and quant.unit.name in self.toMetric) or
            (self.unit == "Metric" and quant.unit.name in self.toImperial) or
            self.unit == "Default"
        ):
            return value, newunit, False  # just return if no unit or matching unit
        elif self.unit == "Metric" and quant.unit.name in self.toMetric:
            multiplier, newunit = self.toMetric[quant.unit.name]
            value = quant.value * multiplier
        elif self.unit == "US" and quant.unit.name in self.toImperial:
            multiplier, newunit = self.toImperial[quant.unit.name]
            value = quant.value * multiplier

        return value, newunit, True

    def convertIngreds(self, butt):
        if butt.text == self.unit:
            return

        self.unit = butt.text

        for ingred in self.ids.labelIngred.children:
            ingred.updateUnit(self.unit)

    def receiveInfo(self, butt):
        app = App.get_running_app()
        info = butt.details
        self.details = dict(info)
        self.theButton = butt

        name = ""
        if validate_url(info["url"]):
            name = "[u][ref=" + info["name"] + "]" + info["name"] + "[/ref][/u]"
        else:
            name = info["name"]

        self.ids.labelName.text = name
        self.ids.labelServings.text = info["servings"]
        self.ids.labelPrep.text = info["preptime"]
        self.ids.labelCook.text = info["cooktime"]
        self.ids.labelTotal.text = info["totaltime"]

        for ingred in info["ingredients"]:
            new = Ingredient(self.unit, self.servings, ingred)
            self.ids.labelIngred.add_widget(new)

        self.ids.labelInstruc.text = info["instructions"]

        imagePath = "pictures/" + info["name"] + ".jpg"
        if os.path.exists(imagePath):
            self.ids.recipeImage.source = imagePath
        else:
            self.ids.recipeImage.source = app.noImage
        app.root.ids.sm.current = "ViewSpec"

    def confirm(self):
        content = ConfirmPopup(text="Are you sure you want to delete this recipe?")
        popup = Popup(
            title="",
            separator_height=0,
            content=content,
            size_hint=(None, None),
            size=(400, 150),
            auto_dismiss=False,
        )
        content.ids.yes.bind(on_release=popup.dismiss)
        content.ids.no.bind(on_release=popup.dismiss)
        popup.bind(on_dismiss=partial(self.check, content))
        popup.open()

    def check(self, widg, *args):
        app = App.get_running_app()
        if widg.yes:
            app.root.ids.sm.get_screen("ViewRec").deleteRecipe(self.theButton)
            app.root.ids.sm.current = "ViewRec"


class ConfirmPopup(GridLayout):
    text = StringProperty()
    yes = False


class GenericPopup(GridLayout):
    text = StringProperty()


class RootWidget(BoxLayout):
    info = {}

    def __init__(self, **kwargs):
        super(RootWidget, self).__init__(**kwargs)
        self.currentBut = self.ids.ViewRecBut


class ImportRecipe(Screen):
    def parse(self, url, *args):
        def handleTime(recipeDict, key):
            if key in recipeDict and recipeDict[key]:
                if type(recipeDict[key]) is timedelta:
                    return app.formatMinutes(recipeDict[key].seconds // 60)
                else:
                    return str(recipeDict[key])
            else:
                return ""

        app = App.get_running_app()

        if not validate_url(url):
            app.pop("URL format is invalid, try again.")
            return

        info = {}
        info["url"] = url
        try:
            recipe = scrape_me(url)
            info["name"] = recipe.title()
            info["servings"] = recipe.yields()
            info["preptime"] = ""
            info["cooktime"] = ""
            info["totaltime"] = app.formatMinutes(recipe.total_time())
            info["ingredients"] = recipe.ingredients()
            info["instructions"] = "\n\n".join(
                [
                    word.strip("\n ")
                    for word in recipe.instructions().split("\n")
                    if word
                ]
            )
            path = "pictures/" + recipe.title() + ".jpg"
            opener = urllib.request.build_opener()
            opener.addheaders = [("User-agent", "Mozilla/5.0")]
            urllib.request.install_opener(opener)
            urllib.request.urlretrieve(recipe.image(), path)

        except Exception:
            print("default recipescrape failed")
            recipe_list = scrape_schema_recipe.scrape_url(url, python_objects=True)
            if len(recipe_list):
                recipe = recipe_list[0]
                if "name" not in recipe:
                    app.pop("Recipe information not found")
                    return
                info["name"] = unescape(str(recipe["name"]))

                if "recipeYield" in recipe:
                    if isinstance(recipe["recipeYield"], int) or isinstance(
                        recipe["recipeYield"], str
                    ):
                        info["servings"] = str(recipe["recipeYield"])
                    elif isinstance(recipe["recipeYield"], list):
                        info["servings"] = str(recipe["recipeYield"][0])
                    else:
                        info["servings"] = ""
                        print(
                            "recipe yield was neither int, string or list"
                        )  # better error checking
                else:
                    print("no recipe yield")
                    info["servings"] = ""

                info["preptime"] = handleTime(recipe, "prepTime")
                info["cooktime"] = handleTime(recipe, "cookTime")
                info["totaltime"] = handleTime(recipe, "totalTime")

                if "recipeIngredient" in recipe:
                    if isinstance(recipe["recipeIngredient"], list):
                        info["ingredients"] = unescape(recipe["recipeIngredient"])
                    elif isinstance(recipe["recipeIngredient"], str):
                        info["ingredients"] = unescape(recipe["recipeIngredient"]).split("\n")
                    else:
                        info["ingredients"] = ""
                        print("ingredients were neither a str or list")
                else:
                    info["ingredients"] = ""

                if "recipeInstructions" in recipe:
                    scrapedInstruct = recipe["recipeInstructions"]
                    instructions = []
                    if isinstance(scrapedInstruct, list):
                        if isinstance(scrapedInstruct[0], dict):
                            for step in scrapedInstruct:
                                if "text" in step:
                                    instructions.append(step["text"].strip("\n"))
                                elif "itemListElement" in step:
                                    instructions.append(step["name"].strip("\n"))
                                    for substep in step["itemListElement"]:
                                        if "text" in substep:
                                            instructions.append(
                                                substep["text"].strip("\n")
                                            )
                        elif isinstance(scrapedInstruct[0], str):
                            instructions = [
                                instruct.strip("\n") for instruct in scrapedInstruct
                            ]
                        else:
                            print("instructions were not a list or a dict")
                    elif isinstance(scrapedInstruct, str):
                        instructions = [
                            word.strip("\n ")
                            for word in scrapedInstruct.split("\n")
                            if word
                        ]
                    else:
                        print("base instructions was not a list or str")

                    info["instructions"] = unescape("\n\n".join(instructions))
                else:
                    info["instructions"] = ""

                path = "pictures/" + info["name"] + ".jpg"

                imagepath = ""
                if "image" in recipe:
                    if isinstance(recipe["image"], str):
                        imagepath = recipe["image"]
                    elif isinstance(recipe["image"], dict):
                        if "url" in recipe["image"]:
                            imagepath = recipe["image"]["url"]
                    elif isinstance(recipe["image"], list):
                        for i in range(len(recipe["image"])):
                            if validate_url(recipe["image"][i]):
                                imagepath = recipe["image"][i]
                                break
                    else:
                        print("imagepath is neither string or list")

                if imagepath:
                    opener = urllib.request.build_opener()
                    opener.addheaders = [("User-agent", "Mozilla/5.0")]
                    urllib.request.install_opener(opener)
                    urllib.request.urlretrieve(imagepath, path)
            else:
                app.pop("Recipe information not found.")
                return

        app.root.ids.sm.get_screen("AddNew").editRecipe(info)
        app.root.ids.sm.current = "AddNew"


class VanillaApp(App):
    offwhite = get_color_from_hex("FCFCFC")
    black = get_color_from_hex("0A0A0A")
    blue = get_color_from_hex("718A9C")
    buttYellow = get_color_from_hex("FFF7D4")
    grey = get_color_from_hex("707070")
    noImage = "graphics/no_image.png"
    ureg = UnitRegistry()

    def build(self):
        self.icon = "graphics/vanilla_B3.ico"

        return RootWidget()

    def on_start(self):
        self.root.ids.sm.get_screen("ViewRec").generateButtons()

    def pop(self, info):
        content = GenericPopup(text=info)
        popup = Popup(
            title="",
            separator_height=0,
            content=content,
            size_hint=(None, None),
            size=(300, 130),
            auto_dismiss=True,
        )
        content.ids.ok.bind(on_release=popup.dismiss)
        popup.open()

    def formatMinutes(self, minutes):
        cooktime = ""
        if minutes > 0:
            hours = minutes // 60
            if hours:
                if hours > 1:
                    cooktime += str(hours) + " hours "
                else:
                    cooktime += str(hours) + " hour "
            remainMin = minutes % 60
            if remainMin:
                if remainMin > 1:
                    cooktime += str(remainMin) + " mins"
                else:
                    cooktime += str(remainMin) + " min"

        return cooktime

    def restoreFocus(self, widg, *ignore):
        widg.focus = True


if __name__ == "__main__":
    VanillaApp().run()
