import tkinter as tk
from tkinter import filedialog, ttk

class InitialSelector:
    #def __init__(self, master, result):
    def __init__(self, master, choice, value):
        # 1. Initialize and hide the master window
        self.master = master
        self.master.title("Initial Choice")
        self.master.geometry("300x400")
        self.master.protocol("WM_DELETE_WINDOW", self.on_close)

        # Variable to hold the radio button selection
        self.choice = choice
        self.value = value

        # --- Setup Radio Buttons ---
        
        tk.Label(master, text="Select your operation:").pack(pady=10)

        # Option 1: Enter String
        radio_string = ttk.Radiobutton(
            master, 
            text="Enter a String", 
            variable=self.choice,
            value="string",
            command=self.radio_click
        )
        radio_string.pack(anchor=tk.W, padx=50)

        # Option 2: Choose File
        radio_file = ttk.Radiobutton(
            master, 
            text="Choose a File", 
            variable=self.choice, 
            value="file",
            command=self.radio_click
        )
        radio_file.pack(anchor=tk.W, padx=50)

        """ Creating a frame for selecting an input file . """
        self.file_input_frame = tk.Frame(self.master, relief=tk.SUNKEN, borderwidth=2, bg="lightgray")
        #self.file_input_frame.pack(pady=(20, 0))

        """ Filling in string mode input frame . """
        
        # A variable that holds path for 
        self.in_file_path = tk.StringVar(value="empty")

        # Button for selecting file mode input skeleton file and label for displaying the file name .
        # Label where file path is displaied .
        tk.Label(self.file_input_frame, text="Out file: " , fg="blue").pack(anchor=tk.W, pady=5)
        tk.Label(self.file_input_frame, textvariable=self.in_file_path , fg="blue").pack(anchor=tk.W, pady=5)
        tk.Button(self.file_input_frame, text="Update", command=self.FileHandler).pack(anchor=tk.W, pady=5)

        """---------------------------------------------------------------------"""

        """ Creating a frame for inputing a symbol sequence . """
        self.string_input_frame = tk.Frame(self.master, relief=tk.SUNKEN, borderwidth=2, bg="lightgray")
        self.string_input_frame.pack(pady=(20, 0))

        """ Filling in string mode input frame . """

        tk.Label(self.string_input_frame, text="Input string:", fg="blue").pack(anchor=tk.W, pady=5)
        self.string_entry = ttk.Entry(self.string_input_frame, width=30)
        self.string_entry.pack(pady=5)

        """ Creating a button to close the initial window for user input . """
        # --- Setup Go Button ---
        self.continue_btn = ttk.Button(self.master, text="Continue", command=self.process_selection)
        self.continue_btn.pack(pady=10)

    """

    1. show skeleton source file or letter sequence . DONE!!!!!!!!!

    2. Maybe allow user to input all the values at first and if needed change .

    file mode:
    input_file or symbol sequence. DONE!!!!!!!!!
    
    output_file
    num_of_drones
    blender_file

    * We need to figure out the empty symbol rendering .

    3. have a function that gets triggered when radio button is clicked . DONE!!!!

    4. Check if there was input . DONE!!!!!!!!!!
    4.1. entry
    4.2. file path

    * Allow group selection and when moved everything moves .

    """

    def radio_click(self):
        """
        A method that gets triggered when a radio button is clicked .
        """
        # Getting selected mode .
        selected_mode = self.choice.get()

        if selected_mode == "file" :
            self.string_input_frame.pack_forget()

            self.file_input_frame.pack(pady=(20, 0))

            self.continue_btn.pack_forget()
            self.continue_btn.pack(pady=10)
            #self.continue_btn.pack(side="top", pady=10)
        else:
            # Hide the label .
            self.file_input_frame.pack_forget()

            self.string_input_frame.pack(pady=(20, 0))

            self.continue_btn.pack_forget()
            self.continue_btn.pack(pady=10)

    def process_selection(self):
        """Gets the choice, destroys the current window, and launches the next."""
        # Retrieving radio button mode .
        selected_mode = self.choice.get()

        # Checking that for the selected mode the appropriate variable is not empty string .
        # If it isn't then we update self.value .
        if selected_mode == "string" and self.string_entry.get().strip() != "":
            user_string = self.string_entry.get().strip()
            self.value.set(user_string)

            self.master.destroy() # Close the InitialSelector window
        elif selected_mode == "file" and self.in_file_path != "" :
            self.value.set(self.in_file_path.get())

            self.master.destroy() # Close the InitialSelector window
            
    def on_close(self):
        """Handles closing the main root window directly."""
        self.master.destroy()

    def FileHandler(self):
        """Opens the File Dialog directly."""
        # Create a temporary root for the file dialog to ensure it appears correctly
        temp_root = tk.Tk()
        temp_root.withdraw() 
        
        filepath = filedialog.askopenfilename(
            title="Select a File",
            ##filetypes=(("Text files", "*.txt"), ("All files", "*.*"))
            filetypes=(("Skeleton files", "*.json"), )
        )
        
        temp_root.destroy()
        
        if filepath:
            self.in_file_path.set(filepath)
            print(f"FILE CHOSEN: {filepath}")
            # Now you would typically pass this filepath to your main application class
            tk.messagebox.showinfo("Result", f"File selected: {filepath}")
        else:
            print("File selection cancelled.")