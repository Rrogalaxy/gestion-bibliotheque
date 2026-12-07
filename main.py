# Title : Main
# Author : theolaederach (Théo Läderach),KayrosSteelhand (Louan Baconnier)
# Last edit :
# Description : The main thread of the program.

import json

from view.app import App

if __name__ == "__main__":
    with open("default_values.json", "r", encoding="utf-8") as file:
        data = json.load(file)
    App().mainloop()
