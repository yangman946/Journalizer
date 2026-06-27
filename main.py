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
    - OPTIONS
        - IMPORT
        - EXPORT
        - LOGIN METHOD

TODO:
- enable writing 
- 

'''

from textual.app import App, ComposeResult
from textual.widgets import Footer, Header, Static, Button, Label, TextArea
from textual.screen import Screen, ModalScreen
from textual.containers import Grid, VerticalScroll, Container


from EntryManager import fileManager

from datetime import datetime


class MenuScreen(Screen):

    def __init__(self, name = None, id = None, classes = None, indexs = None, yearind = None, monthind = None, dayind = None):
        super().__init__(name, id, classes)
        
        self.yearind = yearind
        self.monthind = monthind
        self.dayind = dayind
        # index 0 = menu, index 1 = years, index 2 = months, index 3 = entries
        self.index = indexs
        if self.index == 0:
            self.entries = ["Read Entries", "Write Entries", "Settings", "About", "Lock"]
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
            self.app.push_screen(MenuScreen(indexs=0))
        elif i == 1:
            self.app.push_screen(MenuScreen(indexs=1))
        elif i == 2:
            self.app.push_screen(MenuScreen(indexs=2, yearind=self.yearind)) # returns years
        elif i == 3:
            self.app.push_screen(MenuScreen(indexs=3, yearind=self.yearind, monthind=self.monthind)) # returns months

        

    def on_button_pressed(self, event: Button.Pressed) -> None:
        
        # main menu screen
        if self.index == 0:
            if event.button.id == "b0":
                # read entries
                self.app.push_screen(MenuScreen(indexs=1)) # show years
                
            elif event.button.id == "b1":

                if not fileManager().todayExists():

                    # maybe do a check here to see if we have written an entry today
                    self.app.push_screen(EntryScreen())
                else:
                    self.app.push_screen(MScreen(message="Daily journal limit reached!"))
            elif event.button.id == "b2":
                # settings...
                pass
        elif self.index == 1:
            buttonID = int(event.button.id[1:])
            self.app.push_screen(MenuScreen(indexs=2, yearind=buttonID)) # returns years
        elif self.index == 2:
            buttonID = int(event.button.id[1:])
            self.app.push_screen(MenuScreen(indexs=3, yearind=self.yearind, monthind=buttonID)) # returns months
        elif self.index == 3:
            buttonID = int(event.button.id[1:])
            file = fileManager().getEntry(yearind=self.yearind, monthind=self.monthind, dayind=buttonID) # returns exact entry

            print(file)
            # maybe decrypt first?????
            data = fileManager().getContent(file)
            self.app.push_screen(EntryScreen(readOnly=True, content=data, yearind=self.yearind, monthind=self.monthind, dayind = buttonID))


    def action_quit(self) -> None:
        def check_quit(quit: bool | None) -> None:
            """Called when QuitScreen is dismissed."""
            if quit:
                self.app.exit()
        
        self.app.push_screen(ConfirmScreen(message="Are you sure you want to quit?"), check_quit)
            
            


class EntryScreen(Screen):

    # use this same class for viewing old messages
    def __init__(self, name = None, id = None, classes = None, readOnly = False, content = None, yearind = None, monthind = None, dayind = None):
        super().__init__(name, id, classes)
        self.readonly = readOnly
        self.yearind = yearind
        self.monthind = monthind
        self.dayind = dayind

        self.data = ["", ""]
        if content != None:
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

            yield Grid(
                Container (
                    Label(f"{date}", classes="title"),
                ),
                

                TextArea(id="text_box", placeholder="This entry is empty", text=self.data[1], read_only=self.readonly),
                # adjust buttons to <> for readonly
                
                Container(
                    Button("Done", id="BD", classes="ButtonD"),
                    id="wrapper",
                ),
                
                id="finished",
            )
        else:
            yield Grid(
                Container (
                    Label(f"{date}", classes="title"),
                ),
                

                TextArea(id="text_box", placeholder="Start typing...", text=self.data[1], read_only=self.readonly),
                # adjust buttons to <> for readonly

                id="finished",
            )




    def action_backs(self) -> None:
        if self.readonly: # if we are just reading
            self.app.push_screen(MenuScreen(indexs=3, yearind=self.yearind, monthind=self.monthind))
        else:
            self.app.push_screen(MScreen(message="action disabled for writing, save to go back"))



    def action_next(self) -> None:
        Newcontent, Newyearind, Newmonthind, Newdayind, error, errorcode = self.walk_nextDir(True, self.yearind, self.monthind, self.dayind)
        if not error:
            self.app.push_screen(EntryScreen(readOnly=True, content=Newcontent, yearind=Newyearind, monthind=Newmonthind, dayind=Newdayind))
        else:
            self.app.push_screen(MScreen(message=errorcode))
        # add a modal for write mode: # cannot view in write mode. 

    def action_previous(self) -> None:
        Newcontent, Newyearind, Newmonthind, Newdayind, error, errorcode = self.walk_nextDir(False, self.yearind, self.monthind, self.dayind)
        if not error:
            self.app.push_screen(EntryScreen(readOnly=True, content=Newcontent, yearind=Newyearind, monthind=Newmonthind, dayind=Newdayind))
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

                    yearx, month, formatted_date = fileManager().saveEntry(all_text)    
                
                    Newcontent, Newyearind, Newmonthind, Newdayind = fileManager().find(yearx, month, formatted_date)

                    self.app.push_screen(EntryScreen(readOnly=True, content=Newcontent, yearind=Newyearind, monthind=Newmonthind, dayind=Newdayind))
                    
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




    def on_mount(self) -> None:
        self.app.push_screen(MenuScreen(indexs=0))
    


    

if __name__ == "__main__":
    app = journal()
    app.run()

