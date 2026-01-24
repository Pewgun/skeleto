import tkinter as tk
from tkinter import filedialog, ttk
import os
import json
from decision_selector import DecisionSelector

class SaveSelector:
    #def __init__(self, master, result):
    def __init__(self, editor):
        # 1. Initialize and hide the master window
        self.master = editor.master
        self.editor = editor

        # Creating a dialog from self.master named self.master .
        self.master = tk.Toplevel(self.master)

        self.master.title("Initial Choice")
        self.master.geometry("300x200")
        self.master.protocol("WM_DELETE_WINDOW", self.on_close)

        # Variable to hold the radio button selection
        self.choice = tk.StringVar(self.master, value="skeleton")

        # --- Setup Radio Buttons ---
        
        tk.Label(self.master, text="Select your operation:").pack(pady=10)

        # Option 1: Save skeleton in .csv .
        radio_skeleton_file = ttk.Radiobutton(
            self.master, 
            text="Save skeleton", 
            variable=self.choice, 
            value="skeleton",
            command=self.radio_click
        )
        radio_skeleton_file.pack(anchor=tk.W, padx=50)

        # Option 2: Choose File
        radio_drone_file = ttk.Radiobutton(
            self.master, 
            text="Save drones", 
            variable=self.choice, 
            value="drones",
            command=self.radio_click
        )
        radio_drone_file.pack(anchor=tk.W, padx=50)

        """ Creating a frame for selecting an input file . """
        self.skeleton_output_frame = tk.Frame(self.master, relief=tk.SUNKEN, borderwidth=2, bg="lightgray")
        self.skeleton_output_frame.pack(pady=(20, 0))

        """ Filling in string mode input frame . """
        
        # A variable that holds path for 
        self.skeleton_out_path = tk.StringVar(value="empty")

        # Button for selecting file mode input skeleton file and label for displaying the file name .
        # Label where file path is displaied .
        tk.Label(self.skeleton_output_frame, text="Out file: ", fg="blue").pack(anchor=tk.W, pady=5)
        tk.Label(self.skeleton_output_frame, textvariable=self.skeleton_out_path, fg="blue").pack(anchor=tk.W, pady=5)
        tk.Button(self.skeleton_output_frame, text="Update", command=self.FileHandler).pack(anchor=tk.W, pady=5)

        """---------------------------------------------------------------------"""

        """ Creating a frame for selecting an input file . """
        self.drone_output_frame = tk.Frame(self.master, relief=tk.SUNKEN, borderwidth=2, bg="lightgray")
        #self.file_input_frame.pack(pady=(20, 0))

        """ Filling in string mode input frame . """
        
        # A variable that holds path for .
        self.drone_out_path = tk.StringVar(value="empty")

        # Button for selecting file mode input skeleton file and label for displaying the file name .
        # Label where file path is displaied .
        tk.Label(self.drone_output_frame, text="Out file: " , fg="blue").pack(anchor=tk.W, pady=5)
        tk.Label(self.drone_output_frame, textvariable=self.drone_out_path , fg="blue").pack(anchor=tk.W, pady=5)
        tk.Button(self.drone_output_frame, text="Update", command=self.FileHandler).pack(anchor=tk.W, pady=5)

        """---------------------------------------------------------------------"""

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

        if selected_mode == "skeleton" :
            self.drone_output_frame.pack_forget()

            self.skeleton_output_frame.pack(pady=(20, 0))

            self.continue_btn.pack_forget()
            self.continue_btn.pack(pady=10)
            #self.continue_btn.pack(side="top", pady=10)
        else:
            # Hide the label .
            self.skeleton_output_frame.pack_forget()

            self.drone_output_frame.pack(pady=(20, 0))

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
        elif selected_mode == "file" and self.out_file_path != "" :
            self.value.set(self.out_file_path.get())

            self.master.destroy() # Close the InitialSelector window
            
    def on_close(self):
        """Handles closing the main root window directly."""
        self.master.destroy()

    def save_json(self, file_path):
        # Saving the skeleton's paths in .json .

        sk = {} # Creating a dictonry where we store skeleton data .
        # We save nodes here .
        nodes = {}
        for k, v in self.editor.pos.items():
            # Creating an empty dict for the node .
            nodes[str(k)] = {}

            # Saving x and y coordinates for each node .
            nodes[str(k)]["x"] = int(v[0])
            nodes[str(k)]["y"] = int(v[1])

        """str to int!!!!!!!!!!!!!!!!!!!!"""
        
        sk["nodes"] = nodes

        # Here we are saving edges .
        edges = []
        for u, v in self.editor.edge_widgets.keys():
            edges.append({"node1": str(u), "node2": str(v)})
        
        sk["edges"] = edges

        #p_nodes = self.editor.placed_drones.copy()
        #for node in self.editor.placed_drones:
        sk["placed_nodes"] = self.editor.placed_drones.copy()   

        # Save unit lengths .
        sk["unit_for_x"] = self.editor.unit_for_x
        sk["unit_for_y"] = self.editor.unit_for_y

        # Getting the smallest coord in layout .
        sk["min_x"] = float(self.editor.min_x)
        sk["min_y"] = float(self.editor.min_y)

        # Getting the width and height in canvas .
        sk["width"] = float(self.editor.width)
        #print(self.height)
        sk["height"] = float(self.editor.height)

        # Opening non-existent file !!!!!!!!!!!
        with open(file_path,'w') as f:#Opening file for storing dataset.
            json.dump(sk, f)#Saving data in the file.

        # When loading up we check if there is a .json !!!!!!!!!!!!!!!!!!!
        print("Saved!!!!!")
    
    def save_obj(self, file_path):
        """ Holds the logic for saving drone placements into an .obj file . """
        
        if self.editor.vizulaization_mode != "drones" and False:
            # Entering here if we are not in drones mode and show an error .
            print("You are not in drone vizualiztion mode .")
            return
        
        """
            We can open another winodw that queries if we should overwrite the file
        """

        #print(file_path)
        # We don't need to do this because saveasfilename does it for us .
        if os.path.isfile(file_path) and False:
            #root = tk.Tk()
            #root.withdraw()

            choice = tk.StringVar(value="no")
            
            # Queries yes or no for a question .
            dialog_instance = DecisionSelector(self.master, choice)

            self.master.wait_window(dialog_instance.master)

            #root.mainloop()

            print("lol")

            print(choice.get())

            if choice.get() == "no" and False:
                return

            """
            # Warn user that we are overwritting the existing file and ask if the user agrees .
            print(f"Warning: '{file_path}' already exists.")

            user_input = input("Do you want to overwrite it? (y/n): ")
            if user_input.lower() != 'y':
                print("Operation cancelled. File was not overwritten.")
                return
            """
            
        # Create .obj file .
        #self.blender_file
        try:
            with open(file_path, 'w') as f:
                # Write a header comment.
                f.write("# Generated by skeletO\n")

                node_to_id = {}
                i = 1

                for drone_path in self.editor.drone_paths :
                    start = drone_path["start"]
                    end = drone_path["end"]
                    middle = drone_path["middle_nodes"]

                    if start not in node_to_id:
                        node_to_id[start] = i
                        i+=1

                    if end not in node_to_id:
                        node_to_id[end] = i
                        i+=1

                    for node in middle:
                        #print(node)
                        if (node[0], node[1]) not in node_to_id:
                            node_to_id[(node[0], node[1])] = i
                            i += 1

                # Write all vertices.
                min_y = float("inf")
                #max_y = 0
                for (x, y), val in node_to_id.items():
                    #print(val)
                    min_y = min(min_y, y)
                    #max_y = max(max_y, y)

                for (x, y), val in node_to_id.items():
                    f.write(f"v {x} {self.editor.layout_height - ( y - min_y )} {0}\n")

                """
                print(f"min_y: {min_y}")
                print(f"max_y: {max_y}")
                print(f"diff: {max_y-min_y}")
                print(f"height: {self.layout_height}")
                """

                """

                Here we flip the skeletons .

                new_x = x
                new_y = y - min_y

                flipped_y = height - new_y

                """


                for drone_path in self.editor.drone_paths :
                    start = drone_path["start"]
                    end = drone_path["end"]
                    middle = drone_path["middle_nodes"]

                    current = start
                    for node in middle:
                        f.write(f"l {node_to_id[current]} {node_to_id[(node[0], node[1])]}\n")
                        current = (node[0], node[1])
                    
                    f.write(f"l {node_to_id[current]} {node_to_id[end]}\n")

                print(".obj saved")
            
        except AttributeError:
            pass

    def FileHandler(self):
        """Opens the File Dialog directly."""

        # Create a temporary root for the file dialog to ensure it appears correctly
        #temp_root = tk.Tk()
        #temp_root.withdraw() 

        # Retrieving save mode .
        selected_mode = self.choice.get()

        # Based on the mode open correct file and save the file path .
        if selected_mode == "skeleton" :
            """
            filepath = filedialog.askopenfilename(
                title="Select a File",
                ##filetypes=(("Text files", "*.txt"), ("All files", "*.*"))
                filetypes=(("Skeleton files", "*.json"), )
            )
            """

            new_filepath = filedialog.asksaveasfilename(
                title="Save the New Skeleton File As",
                defaultextension=".json", # Automatically adds .json if the user doesn't
                filetypes=(("Skeleton files", "*.json"),)
            )

            if new_filepath == "":
                print("No file was selected!")
                return
            
            self.skeleton_out_path.set(new_filepath)

            self.save_json(new_filepath)
        else:
            """
            filepath = filedialog.askopenfilename(
                title="Select a File",
                ##filetypes=(("Text files", "*.txt"), ("All files", "*.*"))
                filetypes=(("Skeleton files", "*.obj"), )
            )
            """

            new_filepath = filedialog.asksaveasfilename(
                title="Save the New Skeleton File As",
                defaultextension=".obj", # Automatically adds .json if the user doesn't
                filetypes=(("Skeleton files", "*.json"),)
            )

            if new_filepath == "":
                print("No file was selected!")
                return

            self.drone_out_path.set(new_filepath)

            self.save_obj(new_filepath)

        # Closing the root .
        #temp_root.destroy()

        return
        
        if filepath:
            self.out_file_path.set(filepath)
            print(f"FILE CHOSEN: {filepath}")
            # Now you would typically pass this filepath to your main application class
            tk.messagebox.showinfo("Result", f"File selected: {filepath}")
        else:
            print("File selection cancelled.")