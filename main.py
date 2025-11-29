import tkinter as tk
from src.gui import TimestampApp

def main():
    root = tk.Tk()
    app = TimestampApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()
