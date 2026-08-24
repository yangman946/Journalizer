'''
Journaller 1.0 by clarence yang 29/11/25

Streamlines and organises journals 

Features:

* stores and encrypts local directory of journals 
* requries passkey
* enables organisation and reading of journals - cannot edit however because you can't change the past
* Command line based
* enables easy journal writing 
* automatic labelling 
* only ONE entry allowed per day
* star entries - tag as important
* parse existing entries


SCREENS:

- LOGIN
- MENU
    - READ
        - Years
        - MONTHS
        - DAYS
    - WRITE


23/8 - last worked on:

> was able to encrypt all existing journals and write a login page and read encrypted journals
> unable to display decrypted entries despite accepting user passcode... BUG?

TODO:
- 

'''

from textual.app import App, ComposeResult
from textual.widgets import Footer, Header, Static, Button, Label, TextArea, Switch, Input
from textual.screen import Screen, ModalScreen
from textual.containers import Grid, VerticalScroll, Container
from textual import on


from EntryManager import fileManager, Crypto

from datetime import datetime
import json


class LoginScreen(Screen):
    # Login screen will only be called IF a key has been generated
    def __init__(self, name = None, id = None, classes = None):
        super().__init__(name, id, classes)
    BINDINGS = [("q", "quit", "Quit")]

    def compose(self) -> ComposeResult:
        """Create child widgets for the app."""
        self.title = "Journalizer 1.0"
        self.sub_title = "Secure Login"
        #yield Static("Welcome to Secure Journaller 1.0", classes="title")
        yield Header(show_clock=True)
        yield Footer()
    
        
        


        yield Grid(
            Label("Password Login", id="question"),
            Input(
                placeholder="Enter Password...",
                password= True,
                id = "pw1"
            ),
            Input(
                placeholder="Confirm Password...",
                password= True,
                id = "pw2"
            ),
            Container (
                Button("Login", id="ok", classes="ButtonD"),
                id="wrapper",
            ),

            id="dialogG",
        )
      
        #yield Static("Login to continue", id="titleX")
        
    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == "ok":
            #self.dismiss(True)
            pw1 = self.query_one("#pw1", Input) 
            pw2 = self.query_one("#pw2", Input) 

            val = pw1.value

            if pw1.value == pw2.value:
                self.app.push_screen(MenuScreen(indexs=0, Crypto=val))
            else:
                self.app.push_screen(MScreen(message="Passwords do not match"))

       


    # when pushing MENUSCREEN, make sure CRYPTO is TRUE



class MenuScreen(Screen):

    def __init__(self, name = None, id = None, classes = None, indexs = None, yearind = None, monthind = None, dayind = None, Crypto = None):
        super().__init__(name, id, classes)
        
        self.yearind = yearind
        self.monthind = monthind
        self.dayind = dayind
        # index 0 = menu, index 1 = years, index 2 = months, index 3 = entries
        self.index = indexs

        self.crypto = Crypto # password basically

        """
        Explaination for how Encryption works...

        SO, enabling Encryption is a do once and forget action. 

        WE convert your password into an encryption key which then goes on to encrypt all future entries you write, and decrypts all existing entries
        assuming they were written using the same key. 

        Toggling encryption off in CONFIG does NOT automatically decode your old entries, it only prevents future entries from being encrypted and
        disables the login screen. 

        Likewise, if you then enable encryption, old entries are not automatically encrypted, only future entries are. This allows you to choose which
        entries you want to encrypt or choose to not encrypt. 

        If you want to decrypt/encrypt your entries en masse, there is a function in EntryManager.py that can be called directly to do so. No feature exists
        as of yet to do this via GUI.

        WARNING: Passwords - and by extension, entries written using that password CANNOT be recovered IF lost. 

        You may Use multiple passwords to login, but only entries written with that password may be properly decrypted. 

        The login screen is unlike traditional login screens, you can login using ANY password - granted you have typed it in twice correctly - a feature
        that ensures you do not accidentally encrypt an entry incorrectly due to a password typo, etc. 

        Essentially, whether or not you may be able to read past entries hinges entirely on whether you have entered the same password that was entered
        the day you wrote that entry. 
        """



        if self.index == 0:
            self.entries = ["Read Entries", "Write Entries", "Settings", "About", "Quit"]
        else:
            #self.app.bind("b", "backs", description="Back")
            if self.index == 1:
                self.entries = fileManager().getEntry() 
            elif self.index == 2: # months
                self.entries = fileManager().getEntry(yearind=yearind) # returns months
            elif self.index == 3:
                self.entries = fileManager().getEntry(yearind=yearind, monthind=monthind) # returns days



            

    
    
    BINDINGS = [("b", "backs", "Back"), ("q", "quit", "Quit")]

    def compose(self) -> ComposeResult:
        """Create child widgets for the app."""

        #yield Static("Welcome to Secure Journaller 1.0", classes="title")
        btn = []

        months = [
            "January",
            "February",
            "March",
            "April",
            "May",
            "June",
            "July",
            "August",
            "September",
            "October",
            "November",
            "December"
        ]
        
        sx = "Make your selection"

        if self.index == 1 and fileManager().getRoot() != {}: # make sure that at least one entry exists
            # on years

            btn.append(Button("Latest Entry", id = f"b", classes="ButtonX"))

        for i, item in enumerate(self.entries):
            if self.index == 2:
                item = months[int(item)-1]
                sx = f"Selecting from {fileManager().getEntry()[self.yearind]}"
            elif self.index == 3:
                m = fileManager().getEntry(yearind=self.yearind)[self.monthind]
                sx = f"Selecting from {months[int(m)-1]} {fileManager().getEntry()[self.yearind]}"

                s = len(str(m)) + 6 # returns current month
                item = self.ordinal(int(item[:-s])) # parse file into day 
            btn.append(Button(item, id = f"b{i}", classes="ButtonX"))
        
        
        yield Static("Journalizer 1.0 by Clarence", id="titleMenu")


        yield Static(sx, id="titleX")
        yield Container(
            VerticalScroll(
                *btn,
            ),
            id="wrapper",
        )

       

        yield Header()
        yield Footer()

    def ordinal(self, n: int) -> str:
        # 11, 12, and 13 use 'th' instead of 'st', 'nd', or 'rd'
        if 11 <= (n % 100) <= 13:
            suffix = 'th'
        else:
            # Match the last digit to its suffix, defaulting to 'th'
            suffix = {1: 'st', 2: 'nd', 3: 'rd'}.get(n % 10, 'th')
        
        return f"{n}{suffix}"
    
    def action_backs(self) -> None:
        i = self.index - 1
         # main menu screen
        if i == 0:
            self.app.push_screen(MenuScreen(indexs=0, Crypto=self.crypto))
        elif i == 1:
            self.app.push_screen(MenuScreen(indexs=1, Crypto=self.crypto))
        elif i == 2:
            self.app.push_screen(MenuScreen(indexs=2, yearind=self.yearind, Crypto=self.crypto)) # returns years
        elif i == 3:
            self.app.push_screen(MenuScreen(indexs=3, yearind=self.yearind, monthind=self.monthind, Crypto=self.crypto)) # returns months

    def checkConfig(self):
        # we Check if locked mode is ON
        try:
            path = "config.json"
            with open(path, 'r', encoding='utf-8') as file:
                data = json.load(file)

            return data
        except FileNotFoundError: # incase config doesnt exist
            user_data = {
                "Locked": False 
            }

            # Open a file in write ('w') mode and dump the data
            with open("config.json", "w") as json_file:
                json.dump(user_data, json_file, indent=4)
            return user_data
        except:
            return None
                

    def on_button_pressed(self, event: Button.Pressed) -> None:
        
        # main menu screen
        if self.index == 0:
            if event.button.id == "b0":
                # read entries
                if fileManager().getEntry() == None:
                    self.app.push_screen(MScreen(message="No entries exist."))
             
                    return
                    
                self.app.push_screen(MenuScreen(indexs=1, Crypto=self.crypto)) # show years
                
            elif event.button.id == "b1": # write

                if not fileManager().todayExists():

                    # maybe do a check here to see if we have written an entry today
                    self.app.push_screen(EntryScreen(crypto=self.crypto))
                else:
                    self.app.push_screen(MScreen(message="Daily journal limit reached!"))
            elif event.button.id == "b2":
                # settings...
                #self.app.push_screen(MScreen(message="Feature not implemented yet"))
                x = self.checkConfig()
                self.app.push_screen(ToggleScreen(config=(True if x['Locked'] else False)))
                pass
            elif event.button.id == "b3":
                self.app.push_screen(MScreen(message="Journalizer 1.0 by Clarence yang. Build date 10/07/2026. Github: https://github.com/yangman946/Journalizer"))
                # About
                pass
            elif event.button.id == "b4":
                #self.app.push_screen(MScreen(message="Feature not implemented yet"))
                # Lock

                def check_quit(quit: bool | None) -> None:
                    """Called when QuitScreen is dismissed."""
                    if quit:

                        self.app.exit()
                
                self.app.push_screen(ConfirmScreen(message=("Are you sure you want to quit?")), check_quit)


                pass
        elif self.index == 1:

            
            if event.button.id == "b": # show latest entry


                ### OOps ... this finds the OLDEST entry :P 
                #years = fileManager().getEntry()
                #self.yearind = len(years) - 1 # latest year
                #months = fileManager().getEntry(self.yearind)
                #self.monthind = len(months) - 1 # latest month
                #days = fileManager().getEntry(self.yearind, self.monthind)
                #self.dayind = len(days) - 1 # latest day

                self.yearind = 0
                self.dayind = 0
                self.monthind = 0

                file = fileManager().getEntry(yearind=self.yearind, monthind=self.monthind, dayind=self.dayind) # returns exact entry
                
                print(file)
                # maybe decrypt first?????
                data = fileManager().getContent(file)
                c = self.crypto
                self.app.push_screen(EntryScreen(readOnly=True, content=data, yearind=self.yearind, monthind=self.monthind, dayind = self.dayind, crypto=c))
    
            else:
                buttonID = int(event.button.id[1:])
                self.app.push_screen(MenuScreen(indexs=2, yearind=buttonID, Crypto=self.crypto)) # returns years
        elif self.index == 2:
            buttonID = int(event.button.id[1:])
            self.app.push_screen(MenuScreen(indexs=3, yearind=self.yearind, monthind=buttonID, Crypto=self.crypto)) # returns months
        elif self.index == 3:
            buttonID = int(event.button.id[1:])
            file = fileManager().getEntry(yearind=self.yearind, monthind=self.monthind, dayind=buttonID) # returns exact entry

            print(file)
            # maybe decrypt first?????
            data = fileManager().getContent(file)
            self.app.push_screen(EntryScreen(readOnly=True, content=data, yearind=self.yearind, monthind=self.monthind, dayind = buttonID, crypto=self.crypto))


    def action_quit(self) -> None:
        def check_quit(quit: bool | None) -> None:
            """Called when QuitScreen is dismissed."""
            if quit:
                self.app.exit()
        
        self.app.push_screen(ConfirmScreen(message="Are you sure you want to quit?"), check_quit)

    


            
class ToggleScreen(Screen):
    def __init__(self, name = None, id = None, classes = None, config = False):
        super().__init__(name, id, classes)
        self.config = config
        pass            

    BINDINGS = [("b", "backs", "Back"), ("s", "saves", "Save"), ("q", "quit", "Quit")]

    def compose(self) -> ComposeResult:
        """Create child widgets for the app."""
        yield Header()
        yield Footer()
        yield Static("Journalizer 1.0 by Clarence", id="titleMenu")

        yield Grid(
            Container (
                Label(f"Enable Encryption: {'On' if self.config == True else 'Off'}", id="status", classes="ButtonD"),
                Switch(value= self.config, id="my_toggle", classes="ButtonD"),
                id="wrapper",
            ),
            

            
            
            id="dialogm",
        )

    
    @on(Switch.Changed, "#my_toggle")
    def handle_toggle(self, event: Switch.Changed) -> None:
        status_label = self.query_one("#status", Label)
        self.config = event.value

        status_label.update(f"Enable Encryption: {'On' if self.config == True else 'Off'}")

    def action_backs(self) -> None:
        def check(confirm: bool | None) -> None:
            # save text
            if confirm:
                #self.exit()
                self.app.push_screen(MenuScreen(indexs=0))
                
        self.app.push_screen(ConfirmScreen(message="Discard changes?"), check)
        
    def action_saves(self) -> None:
        def check(confirm: bool | None) -> None:
            # save text
            if confirm:
                #self.exit()

                # save self.config 
                path = "config.json"
                with open(path, 'r', encoding='utf-8') as file:
                    data = json.load(file)

                data['Locked'] = self.config

                with open("config.json", "w") as json_file:
                    json.dump(data, json_file, indent=4)

                self.app.push_screen(MenuScreen(indexs=0))
                
        self.app.push_screen(ConfirmScreen(message="Save changes? Note: changes will be applied on restart."), check)


class EntryScreen(Screen):

    # use this same class for viewing old messages
    # For writing/viewing 
    def __init__(self, name = None, id = None, classes = None, readOnly = False, content = None, yearind = None, monthind = None, dayind = None, crypto = None):
        super().__init__(name, id, classes)
        self.readonly = readOnly
        self.yearind = yearind
        self.monthind = monthind
        self.dayind = dayind

        self.crypto = crypto # password
        self.encrypter = Crypto(password=str(self.crypto))

        self.data = ["", ""]

        self.errorCode = "Entry Encrypted"
        
        if content != None: # readonly 
            # content would be a file location 
            self.data = content



    
    #BINDINGS = [("s", "save", "Save")] # change this to tab
    BINDINGS = [("b", "backs", "Back"), ("s", "save", "Save"), ("q", "quit", "Quit"), ("a", "previous", "Previous Entry"), ("d", "next", "Next Entry")] # change this to tab
    def compose(self) -> ComposeResult:
        """Create child widgets for the app."""
        yield Header()
        yield Footer()
        date = datetime.today().strftime("%d/%m/%y")
        if self.data[0] != "":
            date = self.data[0]
        if not self.readonly:
            # writing
            yield Grid(
                Container (
                    Label(f"{date}", classes="title"),
                ),
                
                
                TextArea(id="text_box", placeholder="Start Typing...", text="", read_only=self.readonly),
                # adjust buttons to <> for readonly
                
                Container(
                    Button("Done", id="BD", classes="ButtonD"),
                    id="wrapper",
                ),
                
                id="finished",
            )
        else:
            # reading
            s = self.data[1]
            if self.crypto != None:
                # gonna decrypt

                clean_text = self.data[1].strip()
                # 2. Check if the user pasted the "b'...' " wrapper, and strip it out
                if clean_text.startswith("b'") and clean_text.endswith("'"):
                    clean_text = clean_text[2:-1]
                elif clean_text.startswith('b"') and clean_text.endswith('"'):
                    clean_text = clean_text[2:-1]

                token_bytes = clean_text.encode('ascii')


                s = self.encrypter.code(token_bytes, False)
                


            yield Grid(
                Container (
                    Label(f"{date}", classes="title"),
                ),
                

                TextArea(id="text_box", placeholder="This entry is empty", text=self.errorCode if s == None else s, read_only=self.readonly),
                # adjust buttons to <> for readonly

                id="finished",
            )




    def action_backs(self) -> None:
        if self.readonly: # if we are just reading
            self.app.push_screen(MenuScreen(indexs=3, yearind=self.yearind, monthind=self.monthind, Crypto=self.crypto))
        else:
            def check(confirm: bool | None) -> None:
                # save text
                if confirm:
                    #self.exit()
                    self.app.push_screen(MenuScreen(indexs=0, Crypto=self.crypto))
                    
            self.app.push_screen(ConfirmScreen(message="Discard changes?"), check)



    def action_next(self) -> None:
        Newcontent, Newyearind, Newmonthind, Newdayind, error, errorcode = self.walk_nextDir(True, self.yearind, self.monthind, self.dayind)
        if not error:
            self.app.push_screen(EntryScreen(readOnly=True, content=Newcontent, yearind=Newyearind, monthind=Newmonthind, dayind=Newdayind, crypto=self.crypto))
        else:
            self.app.push_screen(MScreen(message=errorcode))
        # add a modal for write mode: # cannot view in write mode. 

    def action_previous(self) -> None:
        Newcontent, Newyearind, Newmonthind, Newdayind, error, errorcode = self.walk_nextDir(False, self.yearind, self.monthind, self.dayind)
        if not error:
            self.app.push_screen(EntryScreen(readOnly=True, content=Newcontent, yearind=Newyearind, monthind=Newmonthind, dayind=Newdayind, crypto=self.crypto))
        else:
            self.app.push_screen(MScreen(message=errorcode))

    def walk_nextDir(self, forward = True, yearind = None, monthind = None, dayind = None):
        if not self.readonly:
            # Newcontent, Newyearind, Newmonthind, Newdayind, error
            return None, None, None, None, True, "cannot complete action in write mode!" # cannot walk directory in write mode

        y = yearind
        m = monthind
        d = dayind

        days = fileManager().getEntry(yearind=y, monthind=m)

        # going in descending order:
        # forward means we are going backwards in time

        if forward:
            if d + 1 > len(days) - 1: # are we the last entry of the month?
                months = fileManager().getEntry(yearind=y) # get months of the year
                if m + 1 > len(months) - 1: # if we exceeded the month count of this year
                    years = fileManager().getEntry() # get all years
                    if y + 1 > len(years) - 1: # if we exceeded the year count 
                        # failed
                        return None, None, None, None, True, "reached end of entries!"
                    else:
                        y += 1
                        m = 0
                        d = 0
                else:
                    m += 1
                    d = 0
                
            else:
                d += 1
        else:
            if d - 1 < 0:
                if m - 1 < 0:
                    if y - 1 < 0:
                        return None, None, None, None, True, "reached end of entries!" 
                    else:
                        y -= 1
                        m = len(fileManager().getEntry(yearind=y))-1
                        d = len(fileManager().getEntry(yearind=y, monthind=m))-1
                else:
                    m -= 1
                    d = len(fileManager().getEntry(yearind=y, monthind=m))-1
            else:
                d -= 1

        file = fileManager().getEntry(yearind=y, monthind=m, dayind=d) # returns exact entry

        print(file)
        # maybe decrypt first?????
        data = fileManager().getContent(file)
        return data, y, m, d, False, ""

    def action_save(self) -> None:
        if not self.readonly:
            def check_save(save: bool | None) -> None:
                # save text
                if save:
                    #self.exit()
                    text_area = self.query_one("#text_box", TextArea)
                    all_text = text_area.text

                    if self.crypto != None:
                        # gonna encrypt
                        all_text = Crypto(self.crypto).code(all_text, True).decode('utf-8')
                        

                    yearx, month, formatted_date = fileManager().saveEntry(all_text)    
                
                    Newcontent, Newyearind, Newmonthind, Newdayind = fileManager().find(yearx, month, formatted_date)

                    self.app.push_screen(EntryScreen(readOnly=True, content=Newcontent, yearind=Newyearind, monthind=Newmonthind, dayind=Newdayind, crypto=self.crypto))
                    
            self.app.push_screen(ConfirmScreen(message="Confirm save? (No more edits can be made)"), check_save)
        else:
            self.app.push_screen(MScreen(message="Feature disabled for Read mode"))


class MScreen(ModalScreen[bool]):  
    """Screen with some info """

    def __init__(self, name = None, id = None, classes = None, message = None):
        super().__init__(name, id, classes)
        self.message = message

    def compose(self) -> ComposeResult:
        yield Grid(
            Label(self.message, id="question"),
            Container (
                Button("Ok", id="ok", classes="ButtonD"),
                id="wrapper",
            ),

            id="dialogm",
        )

    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == "ok":
            self.dismiss(True)
 


class ConfirmScreen(ModalScreen[bool]):  
    """Screen with a dialog to quit."""

    def __init__(self, name = None, id = None, classes = None, message = None):
        super().__init__(name, id, classes)
        self.message = message

    def compose(self) -> ComposeResult:
        yield Grid(
            Label(self.message, id="question"),
            Container (
                Button("Yes", id="yes", classes="ButtonD"),
                Button("No", id="no", classes="ButtonD"),
                id="wrapper",
            ),

            id="dialog",
        )

    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == "yes":
            self.dismiss(True)
        else:
            self.dismiss(False)


class journal(App):
    ENABLE_COMMAND_PALETTE = False
    

    CSS_PATH = "css/menu.tcss"

    def checkConfig(self):
        # we Check if locked mode is ON
        try:
            path = "config.json"
            with open(path, 'r', encoding='utf-8') as file:
                data = json.load(file)

            return data
        except FileNotFoundError: # incase config doesnt exist
            user_data = {
                "Locked": False 
            }

            # Open a file in write ('w') mode and dump the data
            with open("config.json", "w") as json_file:
                json.dump(user_data, json_file, indent=4)
            return user_data
        except:
            return None


    def on_mount(self) -> None:
        s = self.checkConfig()
        if not s['Locked']:
            self.app.push_screen(MenuScreen(indexs=0))
        else:
            # login screen
            self.app.push_screen(LoginScreen())
    


    

if __name__ == "__main__":
    app = journal()
    app.run()

