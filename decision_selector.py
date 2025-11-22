import tkinter as tk
from tkinter import filedialog, ttk

class DecisionSelector:
    #def __init__(self, master, result):
    def __init__(self, master, choice):
        # 1. Initialize and hide the master window
        self.root = master

        self.master = tk.Toplevel(master)

        self.master.title("Initial Choice")
        self.master.geometry("300x200")
        self.master.protocol("WM_DELETE_WINDOW", self.on_close)

        # Variable to hold the radio button selection
        self.choice = choice
        #self.value = value

        # --- Setup Radio Buttons ---
        
        tk.Label(master, text="File exists! Do you want to overwrite:").pack(pady=10)

        # Option 1: Enter String
        radio_string = ttk.Radiobutton(
            self.master, 
            text="Yes", 
            variable=self.choice,
            value="yes"
        )
        radio_string.pack(anchor=tk.W, padx=50)

        # Option 2: Choose File
        radio_file = ttk.Radiobutton(
            self.master, 
            text="No", 
            variable=self.choice, 
            value="no"
        )
        radio_file.pack(anchor=tk.W, padx=50)

        """ Creating a button to close the initial window for user input . """
        # --- Setup Go Button ---
        self.continue_btn = ttk.Button(self.master, text="Continue", command=self.process_selection)
        self.continue_btn.pack(pady=10)

    def process_selection(self):
        """Gets the choice, destroys the current window, and launches the next."""
        # Retrieving radio button mode .
        #self.dialog.destroy()
        self.master.destroy()
            
    def on_close(self):
        """Handles closing the main root window directly."""
        #self.dialog.destroy()
        self.master.destroy()

# Why dialog works and master on its own doesn't 