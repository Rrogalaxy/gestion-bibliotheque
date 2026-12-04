# Title : Main
# Author : theolaederach (Théo Läderach),KayrosSteelhand (Louan Baconnier)
# Last edit :
# Description : The main thread of the program.

import json

from controller.auth import createAccount

if __name__ == "__main__":
    print(createAccount("lastname", "firstname", "email", "password_hashed"))

    with open("default_values.json", "r", encoding="utf-8") as file:
        data = json.load(file)
