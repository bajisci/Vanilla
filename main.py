from kivy.app import App
from kivy.uix.widget import Widget
from kivy.uix.button import Button
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.textinput import TextInput
from kivy.uix.anchorlayout import AnchorLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.image import Image, AsyncImage
from kivy.uix.label import Label
from kivy.uix.dropdown import DropDown
from kivy.uix.scrollview import ScrollView
from kivy.uix.spinner import Spinner, SpinnerOption
from kivy.uix.modalview import ModalView
from kivy.graphics import Color
from kivy.metrics import dp
from kivy.storage.dictstore import DictStore
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.config import Config
from kivy.properties import StringProperty
from kivy.properties import ObjectProperty
from kivy.properties import NumericProperty
from kivy.properties import BooleanProperty
from kivy.properties import ListProperty
from kivy.properties import DictProperty
from kivy.utils import get_color_from_hex
from kivymd.uix.menu import MDDropdownMenu
from kivymd.uix.dropdownitem import MDDropDownItem
from kivymd.app import MDApp
from validators import url as validate_url
from quantulum3.parser import parse as unitParse
from datetime import datetime, timedelta
import urllib.request
from urllib.parse import urlparse
from html import unescape
from functools import partial
import scrape_schema_recipe
from recipe_scrapers import scrape_me
import time, threading, re, os.path
from uuid import uuid4
from utils import Schema, MeasSys, Convert, Screens, HexColor

Config.set("input", "mouse", "mouse,multitouch_on_demand")
Config.set("graphics", "height", "720")
Config.set("graphics", "width", "1280")
Config.set("graphics", "minimum_width", "1280")
Config.set("graphics", "minimum_height", "720")
Config.write()

from kivy.core.window import Window

SAVEFILE = "recipes.vanilla"

#Window.bind(on_cursor_enter=lambda *__: Window.maximize())

class AddNewRecipe(Screen):
    details = DictProperty()
    uuid = StringProperty()

    def __init__(self, **kwargs):
        super(AddNewRecipe, self).__init__(**kwargs)
        self.butt = None

    def addRecipe(self):
        app = App.get_running_app()
        viewRec = app.root.ids.sm.get_screen(Screens.ViewRecipes)

        if self.butt:  # if editing a recipe
            viewRec.deleteRecipe(self.butt)
            self.butt = None

        if self.uuid:
            uuid = self.uuid
            self.uuid = ""
        else:
            uuid = uuid4().hex

        self.details["uuid"] = uuid
        self.details[Schema.name] = self.ids.name.text
        self.details[Schema.servings] = self.ids.servings.text
        self.details[Schema.url] = self.ids.url.text
        self.details[Schema.prep] = self.ids.prep.text
        self.details[Schema.cook] = self.ids.cook.text
        self.details[Schema.total] = self.ids.total.text
        self.details[Schema.ingred] = self.ids.ingred.text.split("\n")
        self.details[Schema.instruct] = self.ids.instruc.text
        self.details[Schema.date] = datetime.now().strftime("%Y/%m/%d %H:%M:%S")

        self.ids.name.text = ""
        self.ids.servings.text = ""
        self.ids.ingred.text = ""
        self.ids.instruc.text = ""
        self.ids.prep.text = ""
        self.ids.cook.text = ""
        self.ids.url.text = ""
        self.ids.userImage.source = ""

        store = DictStore(SAVEFILE)
        store.put(
            uuid,
            name=self.details[Schema.name],
            recipeYield=self.details[Schema.servings],
            url=self.details[Schema.url],
            prepTime=self.details[Schema.prep],
            cookTime=self.details[Schema.cook],
            totalTime=self.details[Schema.total],
            recipeIngredient=self.details[Schema.ingred],
            recipeInstructions=self.details[Schema.instruct],
            date=self.details[Schema.date],
        )

        new = RecipeButton(self.details)
        self.details.clear()

        if not viewRec.hasButt:
            viewRec.hasButt = True
        viewRec.buttHolder.add_widget(new)

    def editRecipe(self, info, butt=None):
        app = App.get_running_app()
        self.butt = butt
        self.details = dict(info)
        self.uuid = info["uuid"]
        self.ids.name.text = info[Schema.name]
        self.ids.servings.text = info[Schema.servings]
        self.ids.prep.text = info[Schema.prep]
        self.ids.cook.text = info[Schema.cook]
        self.ids.total.text = info[Schema.total]
        self.ids.ingred.text = "\n".join(info[Schema.ingred])
        self.ids.instruc.text = info[Schema.instruct]
        self.ids.url.text = info[Schema.url]

        imagePath = "pictures/" + self.uuid + ".jpg"

        if os.path.exists(imagePath):
            self.ids.userImage.source = imagePath
        else:
            self.ids.userImage.source = app.noImage


class RecipeButton(Button):
    def __init__(self, info={}, **kwargs):
        super(RecipeButton, self).__init__(**kwargs)
        app = App.get_running_app()
        self.details = dict(info)
        self.ids.buttonLabel.text = self.details[Schema.name]
        url = urlparse(self.details[Schema.url])
        self.ids.webLabel.text = url.netloc
        self.ids.recdateLab.text = self.details[Schema.date].split()[:1][0]
        self.bind(on_press=app.root.ids.sm.get_screen(Screens.ViewSpecific).receiveInfo)

        imagePath = "pictures/" + self.details["uuid"] + ".jpg"

        if os.path.exists(imagePath):
            self.ids.buttonImage.source = imagePath
        else:
            self.ids.buttonImage.source = app.noImage


# class SpinnerOptions(SpinnerOption):
#     def __init__(self, **kwargs):
#         super(SpinnerOptions, self).__init__(**kwargs)
#         app = App.get_running_app()
#         self.background_normal = ""
#         self.background_color = app.buttYellow
#         self.color = app.black

# class sortSpinner(Spinner):
#     def __init__(self, **kwargs):
#         super(sortSpinner, self).__init__(**kwargs)
#         self.option_cls = SpinnerOptions


class MDsortSpinner(MDDropDownItem):
    def __init__(self, **kwargs):
        super(MDsortSpinner, self).__init__(**kwargs)
        menu_items = [{"text": "Name"}, {"text": "Newest"}, {"text": "Oldest"}, {"text": "URL Name"}]

        self.menu = MDDropdownMenu(
            caller=self,
            items=menu_items,
            width_mult=3
        )

        self.menu.bind(on_release=self.change_item)

    def change_item(self, instance_menu, instance_menu_item):
        self.set_item(instance_menu_item.text)
        self.menu.dismiss()


class ViewRecipes(Screen):
    notShownButtons = ListProperty()
    buttHolder = ObjectProperty()
    norecipes = ObjectProperty()
    hasButt = BooleanProperty()

    def on_hasButt(self, instance, value):
        if not value:
            self.norecipes.text = 'No recipes yet! Click "Add New Recipe" or\n "Import Recipe" to add one.'
        self.hide_widget(self.norecipes, value)
        self._hasButt = value

    def hide_widget(self, wid, dohide=True):
        if hasattr(wid, "saved_attrs"):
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
        store = DictStore(SAVEFILE)
        info = {}

        for r in store:
            if r:
                info = store.get(r)
                info["uuid"] = r
                new = RecipeButton(info)
                self.buttHolder.add_widget(new)
                self.hasButt = True

        print(f"time took is {time.time() - start}")

    def deleteRecipe(self, butt):
        store = DictStore("recipes.pickle")

        if store.exists(butt.details["uuid"]):
            store.delete(butt.details["uuid"])

        self.buttHolder.remove_widget(butt)

        if not len(self.buttHolder.children):
            self.hasButt = False

    def sortButtons(self, value):

        key = ""
        way = False
        if value == "Name":
            key = Schema.name
        elif value == "Newest":
            key = Schema.date
            way = True
        elif value == "Oldest":
            key = Schema.date
        elif value == "URL Name":
            key = Schema.url

        if key:
            buttons = self.buttHolder.children[:]
            self.buttHolder.clear_widgets()
            if key == Schema.url:
                buttons.sort(
                    key=lambda x: urlparse(x.details[key]).netloc.lower(), reverse=way
                )
            else:
                buttons.sort(key=lambda x: x.details[key].lower(), reverse=way)
            for button in buttons:
                self.buttHolder.add_widget(button)

    def search(self, text):
        if not self.hasButt:  # nothing to search
            return

        words = text.lower().split()
        aButton = False

        for button in self.buttHolder.children:
            for word in words:
                allWordsFound = True
                if (
                    button.details[Schema.name].lower().find(word) == -1
                    and " ".join(button.details[Schema.ingred]).lower().find(word) == -1
                ):
                    allWordsFound = False
                    break
            if allWordsFound:
                aButton = True
                self.hide_widget(button, False)
            else:
                self.hide_widget(button, True)

        if not aButton:
            self.norecipes.text = "No recipes found, try again."
            self.hide_widget(self.norecipes, False)
        else:
            self.hide_widget(self.norecipes, True)

    def restoreButtons(self):
        if self.hasButt:
            self.hide_widget(self.norecipes, True)
        for button in self.buttHolder.children:
            self.hide_widget(button, False)


class Ingredient(Label):
    scale = NumericProperty(0)

    def __init__(self, unit, servings, text="", **kwargs):
        super(Ingredient, self).__init__(**kwargs)
        self.origIngredient = text
        self.textRef = "[ref=ingred]{t}[/ref]"
        quantities = unitParse(text)
        try:
            if quantities[0].span[0] == 0:
                self.quant = quantities[0]
            else:
                self.quant = None
        except IndexError:
            self.quant = None

        try:
            self.noUnitIngred = text[self.quant.span[1]:]
        except AttributeError:
            self.noUnitIngred = self.origIngredient

        self.updateUnit()

    def updateUnit(self):
        app = App.get_running_app()
        ViewSpec = app.root.ids.sm.get_screen(Screens.ViewSpecific)
        scaled = False

        value, newunit, converted = ViewSpec.convertUnits(self.quant)

        if self.scale:
            scaled = True
            value *= self.scale

        if not value % 1:
            value = int(value)
        else:
            value = round(value, 2)

        if converted:
            self.text = self.textRef.format(
                t=f"[color={HexColor.blue}]{value} {newunit}[/color]{self.noUnitIngred}"
            )
        elif not converted and scaled:
            if self.quant.unit.name == "dimensionless":
                newunit = ""
            else:
                newunit = " " + self.quant.unit.name
            self.text = self.textRef.format(
                t=f"[color={HexColor.blue}]{value}{newunit}[/color]{self.noUnitIngred}"
            )
        else:
            self.text = self.textRef.format(t=f"{self.origIngredient}")

    def updateAmount(self, multiplier):
        if not self.quant:
            return
        self.scale = multiplier
        self.updateUnit()

    def resetAmount(self):
        self.scale = 0
        self.updateUnit()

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
    unit = StringProperty(MeasSys.default)
    scale = NumericProperty(0)

    def on_unit(self, instance, value):
        app = App.get_running_app()
        self.ids.default.background_color = app.offwhite
        self.ids.default.color = app.grey
        self.ids.us.background_color = app.offwhite
        self.ids.us.color = app.grey
        self.ids.metric.background_color = app.offwhite
        self.ids.metric.color = app.grey

        if value == MeasSys.US:
            self.ids.us.background_color = app.blue
            self.ids.us.color = app.black
        elif value == MeasSys.default:
            self.ids.default.background_color = app.blue
            self.ids.default.color = app.black
        elif value == MeasSys.metric:
            self.ids.metric.background_color = app.blue
            self.ids.metric.color = app.black

        self._unit = value

    def convertUnits(self, quant):
        value = 0
        newunit = ""
        converted = False
        if (
            quant
            and self.unit == MeasSys.metric
            and quant.unit.name in Convert.toMetric
        ):
            multiplier, newunit = Convert.toMetric[quant.unit.name]
            value = quant.value * multiplier
            converted = True
        elif (
            quant and self.unit == MeasSys.US and quant.unit.name in Convert.toImperial
        ):
            multiplier, newunit = Convert.toImperial[quant.unit.name]
            value = quant.value * multiplier
            converted = True
        else:
            if quant:
                value = quant.value

        return value, newunit, converted

    def convertIngreds(self, butt):
        if butt.text == self.unit:
            return

        self.unit = butt.text

        for ingred in self.ids.labelIngred.children:
            ingred.updateUnit()

    def is_fraction(self, string):
        # Return True if the string represents a valid fraction.
        return bool(re.search(r"^-?[0-9]+/0*[1-9][0-9]*$", string))

    def scaleIngreds(self, multiplier):
        def multiply(matchobj):
            i = int(matchobj.group(0))
            return f"[color={HexColor.blue}]" + str(int(i * multiplier)) + "[/color]"

        if self.is_fraction(multiplier):
            num, den = multiplier.split("/")
            try:
                wh, num = num.split()
                whole = float(wh)
            except ValueError:
                whole = 0
            multiplier = whole + (float(num) / float(den))

        try:
            multiplier = float(multiplier)
            if not multiplier or multiplier == 1 or self.scale == multiplier:
                return False
        except ValueError:
            return False

        self.scale = multiplier

        for ingred in self.ids.labelIngred.children:
            ingred.updateAmount(multiplier)

        text = self.details[Schema.servings]
        self.ids.labelServings.text = re.sub(r"\d+", multiply, text)

    def resetScale(self):
        if not self.details:
            return
        self.ids.labelServings.text = self.details[Schema.servings]

        for ingred in self.ids.labelIngred.children:
            ingred.resetAmount()

        self.scale = 0

    def receiveInfo(self, butt):
        app = App.get_running_app()
        info = butt.details
        self.details = dict(info)
        self.theButton = butt

        name = ""
        if validate_url(info[Schema.url]):
            name = (
                "[u][ref=" + info[Schema.name] + "]" + info[Schema.name] + "[/ref][/u]"
            )
        else:
            name = info[Schema.name]

        self.ids.labelName.text = name
        self.ids.labelServings.text = info[Schema.servings]
        self.ids.labelPrep.text = info[Schema.prep]
        self.ids.labelCook.text = info[Schema.cook]
        self.ids.labelTotal.text = info[Schema.total]

        for ingred in info[Schema.ingred]:
            new = Ingredient(self.unit, self.servings, ingred)
            self.ids.labelIngred.add_widget(new)

        self.ids.labelInstruc.text = info[Schema.instruct]

        imagePath = "pictures/" + info["uuid"] + ".jpg"
        if os.path.exists(imagePath):
            self.ids.recipeImage.source = imagePath
        else:
            self.ids.recipeImage.source = app.noImage
        app.root.ids.sm.current = Screens.ViewSpecific

    def confirm(self):
        content = ConfirmPopup(text="Are you sure you want to delete this recipe?")
        popup = ModalView(
            size_hint=(None, None),
            size=(dp(400), dp(150)),
            auto_dismiss=False,
        )
        popup.add_widget(content)
        content.ids.yes.bind(on_release=popup.dismiss)
        content.ids.no.bind(on_release=popup.dismiss)
        popup.bind(on_dismiss=partial(self.check, content))
        popup.open()

    def check(self, widg, *args):
        app = App.get_running_app()
        if widg.yes:
            app.root.ids.sm.get_screen(Screens.ViewRecipes).deleteRecipe(self.theButton)
            app.root.ids.sm.current = Screens.ViewRecipes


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

    def on_touch_down(self, touch):
        if touch.button in ("right", "middle", "mouse4", "mouse5"):
            return
        else:
            super(RootWidget, self).on_touch_down(touch)


class ImportRecipe(Screen):
    def parse(self, url, *args):
        self.load = ModalView(
            size_hint=(None, None),
            size=(dp(128), dp(128)),
            auto_dismiss=False,
        )
        content = Image(source="graphics/loading.gif", anim_delay=0.05)
        self.load.add_widget(content)
        self.load.open()

        thread = threading.Thread(target=partial(self._parse, url))
        thread.start()

    def _parse(self, url):
        def handleTime(recipeDict, key):
            if key in recipeDict and recipeDict[key]:
                if type(recipeDict[key]) is timedelta:
                    return app.formatMinutes(recipeDict[key].seconds // 60)
                else:
                    return str(recipeDict[key])
            else:
                return ""
        app = App.get_running_app()

        url = url.strip(" \n")
        if not validate_url(url):
            app.pop("URL format is invalid, try again.")
            self.load.dismiss()
            return

        info = {}
        uuid = None
        url = url.replace("www.", "")
        info[Schema.url] = url
        time.sleep(1)
        try:
            recipe = scrape_me(url)
            info[Schema.name] = recipe.title()
            info[Schema.servings] = recipe.yields()
            info[Schema.prep] = ""
            info[Schema.cook] = ""
            info[Schema.total] = app.formatMinutes(recipe.total_time())
            info[Schema.ingred] = recipe.ingredients()
            info[Schema.instruct] = "\n\n".join(
                [
                    word.strip("\n ")
                    for word in recipe.instructions().split("\n")
                    if word
                ]
            )
            uuid = uuid4().hex
            info["uuid"] = uuid
            path = "pictures/" + uuid + ".jpg"
            opener = urllib.request.build_opener()
            opener.addheaders = [("User-agent", "Mozilla/5.0")]
            urllib.request.install_opener(opener)
            urllib.request.urlretrieve(recipe.image(), path)
            self.load.dismiss()
        except Exception:
            print("default recipescrape failed")
            recipe_list = scrape_schema_recipe.scrape_url(url, python_objects=True)
            if len(recipe_list):
                recipe = recipe_list[0]
                if Schema.name not in recipe:
                    app.pop("Recipe information not found")
                    self.load.dismiss()
                    return
                info[Schema.name] = unescape(str(recipe[Schema.name]))

                if Schema.servings in recipe:
                    if isinstance(recipe[Schema.servings], int) or isinstance(
                        recipe[Schema.servings], str
                    ):
                        info[Schema.servings] = str(recipe[Schema.servings])
                    elif isinstance(recipe[Schema.servings], list):
                        info[Schema.servings] = str(recipe[Schema.servings][0])
                    else:
                        info[Schema.servings] = ""
                        print(
                            "recipe yield was neither int, string or list"
                        )  # better error checking
                else:
                    print("no recipe yield")
                    info[Schema.servings] = ""

                info[Schema.prep] = handleTime(recipe, Schema.prep)
                info[Schema.cook] = handleTime(recipe, Schema.cook)
                info[Schema.total] = handleTime(recipe, Schema.total)

                if Schema.ingred in recipe:
                    if isinstance(recipe[Schema.ingred], list):
                        info[Schema.ingred] = unescape(recipe[Schema.ingred])
                    elif isinstance(recipe[Schema.ingred], str):
                        info[Schema.ingred] = unescape(recipe[Schema.ingred]).split(
                            "\n"
                        )
                    else:
                        info[Schema.ingred] = ""
                        print("ingredients were neither a str or list")
                else:
                    info[Schema.ingred] = ""

                if "recipeInstructions" in recipe:
                    scrapedInstruct = recipe["recipeInstructions"]
                    instructions = []
                    if isinstance(scrapedInstruct, list):
                        if isinstance(scrapedInstruct[0], dict):
                            for step in scrapedInstruct:
                                if "text" in step:
                                    instructions.append(step["text"].strip("\n"))
                                elif "itemListElement" in step:
                                    instructions.append(step[Schema.name].strip("\n"))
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

                    info[Schema.instruct] = unescape("\n\n".join(instructions))
                else:
                    info[Schema.instruct] = ""

                uuid = uuid4().hex
                info["uuid"] = uuid
                path = "pictures/" + uuid + ".jpg"

                imagepath = ""
                if Schema.image in recipe:
                    if isinstance(recipe[Schema.image], str):
                        imagepath = recipe[Schema.image]
                    elif isinstance(recipe[Schema.image], dict):
                        if Schema.url in recipe[Schema.image]:
                            imagepath = recipe[Schema.image][Schema.url]
                    elif isinstance(recipe[Schema.image], list):
                        for i in range(len(recipe[Schema.image])):
                            if validate_url(recipe[Schema.image][i]):
                                imagepath = recipe[Schema.image][i]
                                break
                    else:
                        print("imagepath is neither string or list")

                if imagepath:
                    opener = urllib.request.build_opener()
                    opener.addheaders = [("User-agent", "Mozilla/5.0")]
                    urllib.request.install_opener(opener)
                    urllib.request.urlretrieve(imagepath, path)
                self.load.dismiss()
            else:
                app.pop("Recipe information not found.")
                self.load.dismiss()
                return

        app.root.ids.sm.get_screen(Screens.AddNew).editRecipe(info)
        app.root.ids.sm.current = Screens.AddNew


class VanillaApp(MDApp):
    offwhite = get_color_from_hex(HexColor.offwhite)
    black = get_color_from_hex(HexColor.black)
    blue = get_color_from_hex(HexColor.blue)
    buttYellow = get_color_from_hex(HexColor.yellow)
    grey = get_color_from_hex(HexColor.grey)
    noImage = "graphics/no_image.png"
    savefile = "recipes.vanilla"

    def __init__(self, **kwargs):
        #self.theme_cls.primary_palette = "Teal"
        #self.theme_cls.accent_palette = "Teal"
        super(VanillaApp, self).__init__(**kwargs)

    def build(self):
        self.icon = "graphics/vanilla_B3.ico"

        return RootWidget()

    def on_start(self):
        self.root.ids.sm.get_screen(Screens.ViewRecipes).generateButtons()

    def pop(self, info):
        content = GenericPopup(text=info)
        popup = ModalView(
            size_hint=(None, None),
            size=(dp(300), dp(130)),
            auto_dismiss=True,
        )
        popup.add_widget(content)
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
