import tkinter as tk
from gui.app_window import EpidemicApp


if __name__ == "__main__":
    root = tk.Tk()
    app = EpidemicApp(root)
    root.mainloop()