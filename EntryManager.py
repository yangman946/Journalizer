'''
Manages journal entries:
* stores entries
* Dates  entries
* encryption/decryption
* directory manager


future features
* backup online
*
'''


from cryptography.fernet import Fernet
from datetime import datetime
from pathlib import Path
from os import listdir, walk
from os.path import isfile, join

class Crypto:
    # responsible for cryptography, etc.
    def __init__(self, k):
        self.key = k
        self.cipher_suite = Fernet(self.key)

    def Encrypt(self, input):
        return self.cipher_suite.encrypt(input)
        
    
    def Decrypt(self, input):
        return self.cipher_suite.decrypt(input)


# main class --> will use crypto class to help encrypt/decrypt
class fileManager:
    def __init__(self):
        self.path = "journals/" # where we store our journals
        
        #self.crypto = Crypto(None)


        self.values = {}

        for (dirpath, dirnames, filenames) in walk(self.path):

            template = {
                "folders": dirnames,
                "entries": filenames
            }
            self.values[dirpath] = template


        # sort the years, months and days
        self.refresh()


    def refresh(self):
        for key, value in self.values.items():
            # Sort folders numerically (descending)
            value["folders"].sort(key=int, reverse=True)

            # Sort entries by the number before .txt (descending)
            value["entries"].sort(
                key=lambda x: int(x.removesuffix(".txt")),
                reverse=True
        )

        print(self.values)

    def checkEntry(self):

        pass

    def saveEntry(self, content):
        now = datetime.now()
        yearx = now.year
        day = now.strftime("%d").lstrip("0")
        month = now.strftime("%m").lstrip("0")
        year = now.strftime("%y")

        formatted_date = f"{day}{month}{year}"




        # Define file path
        file_path = Path(f"journals/{yearx}/{month}/{formatted_date}.txt")

        # Create the parent directory if it doesn't exist
        file_path.parent.mkdir(parents=True, exist_ok=True)

       



        with open(f"journals/{yearx}/{month}/{formatted_date}.txt", "w", encoding="utf-8") as file:
            file.writelines(f"{day}/{month}/{year}")
            file.write("\n")
            file.write("\n")
            file.write(content)
            file.flush()
            


        # find where it is saved
        self.refresh()
        return yearx, month, formatted_date

    def find(self, yearx, month, formatted_date):
        years = self.values["journals/"]["folders"]
        yearind = years.index(str(yearx))
        months = self.values[f"journals/{yearx}"]["folders"]
        monthind = months.index(str(month))
        days = self.values[f"journals/{yearx}\\{month}"]["entries"]
        dayind = days.index(f"{formatted_date}.txt")


        # Newcontent, Newyearind, Newmonthind, Newdayind
        return self.getContent(self.getEntry(yearind, monthind, dayind)), yearind, monthind, dayind

    def todayExists(self):
        now = datetime.now()
        
        yearx = now.year
        day = now.strftime("%d").lstrip("0")
        month = now.strftime("%m").lstrip("0")
        year = now.strftime("%y")
        formatted_date = f"{day}{month}{year}"
        path = f"journals/{yearx}/{month}/{formatted_date}.txt"

        p = Path(path)

        return p.exists()


    def getEntry(self, yearind = None, monthind = None, dayind = None):


        # returns list of years
        years = self.values["journals/"]["folders"]
        if yearind == None:
            return years


        # return list of months
        year = years[yearind]
        months = self.values[f"journals/{year}"]["folders"]

        if monthind == None:
            return months
        
        # returns list of days
        month = months[monthind]
        days = self.values[f"journals/{year}\\{month}"]["entries"]

        if dayind == None:
            return days

        name = days[dayind]

        # return the file itself
        file = f"journals/{year}/{month}/{name}"
        return file
    

    def getContent(self, path):
        try:
            with open(path, "r", encoding ="utf-8") as file:
                content = file.readlines()
                return [content[0], "".join(content[1:])]
        except:
            return [None, "An error has occured when reading this document"]

        


        

# temporary script to port over existing entries - may be implemented as a feature
class Importer:
    def __init__(self):
        pass

if __name__ == "__main__":
    app = fileManager()
    
