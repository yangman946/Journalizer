'''
Manages journal entries:
* stores entries
* Dates  entries
* encryption/decryption
* directory manager


future features
* backup online
*



SCRAP EVERYTHING....

Actually, by default, every entry WIll be ENCRYPTED...

It will be decrypted and displayed upon request...

But the text file itself is NOT modified

The security will be to input the KEY

A key will be generated based on user preference and On start. 
'''


from cryptography.fernet import Fernet
from cryptography.fernet import InvalidToken
from datetime import datetime
from pathlib import Path
from os import listdir, walk
from os.path import isfile, join

import base64
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC

class Crypto:
    # responsible for cryptography, etc.
    def __init__(self, password):
        """
        try:
            self.key = self.load_key()
            self.cipher_suite = Fernet(self.key)
        except:
            self.write_key()
            self.key = self.load_key()
            self.cipher_suite = Fernet(self.key)
        """

        salt = b"unique_static_salt" 

        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=32,
            salt=salt,
            iterations=480000,
        )
        password_key = base64.urlsafe_b64encode(kdf.derive(password.encode('utf-8')))
        self.cipher_suite = Fernet(password_key)

        
    """
    def write_key(self):
        key = Fernet.generate_key()
        with open('key.key', "wb") as key_file:
            key_file.write(key)

    def load_key(self):
        file = open('key.key', 'rb')
        key_ = file.read()
        file.close()
        return key_
    
    """


    # used to encrypt/decrypt everything at once <-- DO THIS ONCE!
    # FOR DEBUG PURPOSES ONLY
    def Cycle(self, encrypt):
        for root, _, files in walk("journals"):
            for filename in files:
                filepath = join(root, filename)

                with open(filepath, "r", encoding ="utf-8") as f:
                    
                    content = f.readlines()
                    data = [content[0], "".join(content[1:])]

                try:
                    if encrypt:
                        newdata = self.cipher_suite.encrypt(data[1].encode('utf-8'))
                    else:
                        newdata = self.cipher_suite.decrypt(data[1])
                except InvalidToken:
                    print(f"Skipping {filepath}: invalid key or file not encrypted.")
                    continue

                with open(filepath, "w", encoding="utf-8") as f:
                    f.writelines(content[0])
                    f.write("\n")
                    f.write("\n")
                    f.write(str(newdata))
                    f.flush()

                print(f"Processed {filepath}")


    # used to encrypt/decrypt only once 
    
    def code(self, data, encrypt):
        try:
            if encrypt:
                Newdata = self.cipher_suite.encrypt(data.encode('utf-8'))
                return Newdata
            else:
                Newdata = self.cipher_suite.decrypt(data)
                return Newdata.decode('utf-8')
        except InvalidToken:
            return None
            

            
    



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
        
        try:
            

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
        except:
            return None


    def getRoot(self):
        return self.values
    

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
    #app = fileManager()

    # bulk encrypt entries method
    password = input("Password: ")

    if password == input("Confirm Password: "):
        app = Crypto(password)
        app.Cycle(True)

    
