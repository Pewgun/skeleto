import tkinter as tk
import regex as re
from save_window import *
from colors import Color
#from tkinter import messagebox

"""
    ---------

    We have that an integral is a lim where dx approaches 0 thus it never reaches zero but get infinitesimally close.

    My question is as following. So, we sum over these dimensions with Forier series that are very close to being orthogonal. 
    Then why this small difference doesn't add up via infinity over which these dimensions are added
    because even though there infinitesimal difference it can accumulate over infinite.

    ---------
    
    for infinity so why this gap doesn't accumulate even though it is infinitesimal
    as in why because there is this infinitesimal difference between perfect 90 degrees so can't there technically be a way for it to behave in a 
    way that there are more dimensions within the space?

"""

""""
    
    1. In 'drones' mode only allow deletion action .

    2. Create a function for adjusting the move mode . DONE!!!!!!!!!
        2.1. Create functions for different modes .

    3. Create the right checkboxes . DONE!!!!!!!!!!

    4. Make sure only one checkbox can be selected . DONE!!!!!!!!!! Radio buttons .

    5. To my algorithm add a chance to remove a drone and place drones again if the last gap is way too different from distance .

    6. When deleing remove from placed_drone list and when undo place it back .
    
    """

"""
    
    1. I need to be able the slider and entry to change the unit length based on the value that slider and entry hold . DONE!!!!!!!!!!

    2. I want slider and entry be right below the label . DONE!!!!!!!!!

    3. I cannot get out of the entry element . Not Needed!!!!!!!!!

    4. Entry cannot be modified because of slider . DONE!!!!!!!!!!

    5. Maybe make values of float not only int . DONE!!!!!!!!!!

    6. Compare pivot distances .
    
    """

"""
    
    2. Allos the values to have not only integers but alos floats . DONE!!!!!!!!!! resolution = 0.1

    3. Create a button for update . DONE!!!!!!!!!!
        3.1.    If everything is valid then update the drone placement .
                Do this when in drone placement mode .
        3.2. We can be in 'drones' mode then button sets the new height if everything is valid .
        3.3. If not in the drones mode then we just adjust the height of the layout . DONE!!!!!!!!!!

        3.4. We choose the height and then when the button gets clicked we have that the canvas changes .
    
    """

"""
    
    1. It should be able to create a simple workflow where I can get from text to blender without coding . "Coca Cola" "Happy Birthday" "590+" . John Doe .

    2. Create .obj file and drone placement .

    3. Create a function that adjust layout heigth and if needed recalculates drone placement . DONE!!!!!!!!!!
    3.1. Remove print statements in the algo and see how quick is the change in drone placement . DONE!!!!!!!!!!

    4. Add code to entry . DONE!!!!!!!!!!
    5. Error code . DONE!!!!!!!!!!
    6. Update button for changing drone placement . DONE!!!!!!!!!!

    7. Figure out the width of the master .

    """

"""
        
        1. Layout height gets smaller but self.unit_for_y stays the same . DONE!!!!!!!!!!!

        2. Maybe make so that layout changes but in terms of pixels nothing changes . DONE!!!!!!!!!!

        3. Line 630, radius size figure that out . DONE!!!!!!!!!!

        4. When using slider in 'drones' mode the skeleton disappears ! DONE!!!!!!!!!!
            4.1. If we in 'drones' mode when using slider we have that every time slider gets triggered we have that drone placements are recalculated . DONE!!!!!!!!!
            4.2. Add this to entry .
            4.3. remove duplicate in slider .
            4.4. Add error window .
            4.5. Maybe allow the user to choose the height and then press a button and then place drones .
            4.6. bazzi beautiful

        6. Don't delete undo_list when switching in mode but save it .

        7. Get the right width .

        # Check how pivots are created !!!!!!!!!!!! paths, pivots = self.find_points() compare to what we do when 'c' is pressed . DONE!!!!!!!!!!

        8. We can use html and css for gui .

        9. https://help.obsidian.md/publish/limitations
        9.1. uzdevumi.lv, e-klase
        9.2. lia, bizness.lv
        9.3. Create a weighted graph and vizualize it .
        9.4. We should know what is studied and proficiency .
        9.5. Erika direktors patīk ai
        
    """

"""
        
        1. We can change the layout directly or translate current layout to the layout we want keeping the initial layout untouched .
        1.1. We can check how layout should look as in if we have currently height 50 we translate it to 10 but keep the initial layout saved .
        1.2. We can save for example the layout for letter 'a' in some file and then have copy of this file and do any manipulation we want without losing the main file .
        
    """

class SideBar:
    def __init__(self, editor):
        # Holds reference to editor .
        self.editor = editor

        # Define the range for our slider and input box .
        self.min_val = 7
        self.max_val = 100

        # Holds control frame that is within the main frame in editor .
        self.control_frame = self.editor.control_frame

        # Settip up the control frame .
        self.execute()

    def update_mode(self):
        """
        A method for updating main mode .
        """

        self.editor.mode_id = self.my_mode_selection.get() - 1 # UPdating editor's mode id .

        if (self.editor.mode_id + 1) == 1:
            # If we have the first mode we need to show extra options .
            self.widget_frame.pack(pady=(20, 0))
        else:
            # Hide the label .
            self.widget_frame.pack_forget()

    def move_mode_selection(self):
        """
        A method for updating move mode type .
        """

        self.move_mode = self.move_mode_selection.get() - 1

        # When choosing some mode we might to need to change the state of the canvas editor .
        # Check if drones mode and allow only node deletion .

        if self.move_mode == 1:
            # Entering here if we have correction line selected .

            # 1. Create a vertical line for starters with one circle and we can use this circle to move this circle .

            # 2. Add 2 options that selected node moves horizontally on to this vertical line
            # 2.1. also when we press one node then this vertical node takes x coordinate of this nodes center .

            pass
    
    def validate_input_chars(self, new_char):
        """
        Validates that the new character is a number. This is a very loose check.
        %S is the single character being typed.
        """

        if new_char.isdigit() or new_char == '.' or new_char == "":
            return True
        else:
            #self.error_label.config(text="Only numbers are allowed.")
            return False
    
    def on_slider_change_update_entry(self, value):
        """
        A mtehod that updates the entry box when the slider is moved .
        """

        print("slider")
        if self.change_op_variable:
            self.error_label.config(text="VALID", fg="green")
            self.change_op_variable = False # Setting to False to resemble that variable was changed .
            self.entry_var.set(str(value)) # Updating entry's value .
        else:
            self.change_op_variable = True

    def updating_height_and_pos(self):
        """
        A method for updating the height and positions .
        """

        # Retrieving the new height .
        new_height = float(self.entry_var.get())
        # Calculating the scale that tells us how to change the symbol heights .
        self.scale_layout = new_height/self.editor.layout_height # self.layout_height doesn't exist .

        # Updating editor's layout height .
        self.editor.layout_height = new_height
        
        # Changing units so that we would have a letter of the same height in terms of pixels .
        self.editor.unit_for_x = (self.editor.height - 2*self.editor.margin)/self.editor.layout_height
        self.editor.unit_for_y = self.editor.unit_for_x

        # Changing min values for x and y .
        self.editor.min_x *= self.scale_layout
        self.editor.min_y *= self.scale_layout

        # Calculating new node positions .
        new_pos = {}
        for k, v in self.editor.pos.items():
            new_pos[k] = (self.scale_layout*v[0], self.scale_layout*v[1])

        # Updating editor's positions with just calculated positions .
        self.editor.pos = new_pos

    def update_height_or_drones(self):
        """
        A method that either updates the height of symbols or drones .
        """

        if self.editor.vizulaization_mode == 'drones' :
            # Cahnging self.pos to skeleton positions .
            # We do this when we are in the 'drones' mode self.pos[] doesn't hold the skeleton that is crucial for placing drones .
            self.editor.pos = self.editor.skeleton_node_pos # This solves the fact that I had key error .

        # Updating the height and positions .
        self.updating_height_and_pos()

        if self.editor.vizulaization_mode != 'drones' :
            self.editor.draw_graph_from_widgets()
        else:
            """ This where we are going to work . """

            paths, pivots = self.editor.find_points()

            from drone_place_algo import put_drones

            pivot_coords = []
            for pivot in pivots:
                pivot_coords.append(self.editor.pos[pivot]) # pivot is a string. Why?

            _, points, _ = put_drones(self.editor, paths, pivot_coords, self.editor.number_of_drones)

            """ Drawing drones . """

            self.editor.canvas.delete("all")

            # Draw edges .
            for u, v in self.editor.graph.edges():
                # Getting coordinates of the two points the define the edge .
                x1, y1 = self.editor.to_canvas_coords(*self.editor.pos[u])
                x2, y2 = self.editor.to_canvas_coords(*self.editor.pos[v])
                
                # Drawing a line .
                line = self.editor.canvas.create_line(x1, y1, x2, y2, fill='black')

                # Saving the line object .
                self.editor.edge_widgets[(u, v)] = line

            # Storing the real skeleton's positions .
            # We store it because later we change it to the drone positions .
            # When we change to the drone positions we cannot anymore get self.pos used for drawing lines before .
            self.editor.skeleton_node_pos = self.editor.pos

            # Drawing drones .
            self.editor.pos = {tuple(p): (p[0], p[1]) for p in points} # Now self.pos stores drone positions .

            """
            
            1. We want to redraw the skeleton that used self.pos before but now we have updated self.pos .
            2. We should use self.skeleton_node_pos .

            """

            for p in points: #pivots:
                node = tuple(p)
                self.editor.draw_create_node(node, delete=False)
    
    def on_entry_change_update_slider(self, *args):
        """
        Validates the entry box's value in real-time and updates the slider.
        """
        input_value = self.entry_var.get()

        # Allow empty string (when user deletes everything)
        if not input_value:
            return

        #self.slider_var.set(input_value) # Update the slider's variable
        
        if re.fullmatch(r'^\d+(\.\d{1})?$', str(input_value)) is None:
            print("not valid")
            self.error_label.config(text="NOT VALID FORM", fg="red")
            #self.error_label.config(text="NOT VALID FORM")
            return

        if not self.change_op_variable:
            self.change_op_variable = True
            return

        value = float(input_value)
        if self.min_val <= value <= self.max_val:
            self.error_label.config(text="VALID", fg="green")
            self.slider_var.set(value) # Update the slider's variable .
            return
            """
            
            1. When we update self.slider_var we have that it updates self.entry.var and dosen't let 0 to disappear from self.entry . DONE!!!!!!!!!
            1.1. Maybe create antoher value that is intemediary between self.slide_var and self.entry_var . DONE!!!!!!!!!!
            1.2. When slider changes value it is always of the right from . INCLUDED!!!!!!!!!!
            
            """
        else:
            self.error_label.config(text="NOT VALID RANGE", fg="red")

    def update_btn(self):
        """
        A method for updating the canvas .
        """
        value = self.error_label.cget('text')
        if  value == 'VALID' or value == 'UPDATED':
            # Enter here only if the input is "valid" or "UPDATED" .

            self.error_label.config(text="COMPUTING")

            self.update_height_or_drones()

            self.error_label.config(text="UPDATED")
    
    def var_set_up(self):
        """
        Setting up variables for the slider and entry .
        """

        self.slider_var = tk.DoubleVar(value=self.editor.layout_height)  # For the Scale widget
        self.entry_var = tk.StringVar(value=str(self.slider_var.get())) # For the Entry widget

        self.entry_var.trace_add('write', self.on_entry_change_update_slider)
        self.change_op_variable = True
    
    def validate_positive_whole_number(self, P):
        """
        Validation function for Tkinter Entry.
        Returns True if P is empty, or a string representing a 
        positive whole number (1, 2, 3, ...).
        P is the attempted new value of the Entry.
        """
        # 1. Allow empty string (to permit deletion)
        if P == "":
            return True
        
        # 2. Check if all characters are digits
        if P.isdigit():
            # 3. Check if the number is greater than 0
            if int(P) > 0:
                return True
        
        # Otherwise, reject the input
        return False
    
    def validate_min_dist_number(self, P):
        if P == "":
            return True
        
        #if re.fullmatch(r'^\d+(\.\d{1})?$', str(P)) is None:
        if re.fullmatch(r"^\d+(\.\d?)?$", str(P)) is None:
            return False
        else:
            return True
        
        # 1. Allow empty string (to permit deletion)
        if P == "":
            return True
        
        # 2. Check if all characters are digits
        print(P)
        if P.isdigit():
            return True
        
        if P == '.':
            return True
        
        # Otherwise, reject the input
        return False
    
    def submit_value(self):
        """Function called when the submit button is pressed."""
        # Get the current value from the Entry widget
        value_str = self.entry_drone_num.get()
        
        # We need to perform a final check in case the user pasted invalid text 
        # (though using 'key' validation largely prevents this).
        if value_str and value_str.isdigit() and int(value_str) > 0:
            final_number = int(value_str)
            self.editor.number_of_drones = final_number
            self.drone_count_var.set(str(self.editor.number_of_drones))

    def submit_value_min_dist(self):
        value_str = self.entry_min_dist.get()

        #if re.fullmatch(r'^\d+(\.\d{1})?$', str(value_str)) is None:
        #    return
        #else:
        if value_str != "": # !!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!
            final_number = float(value_str)
            self.editor.min_dist = final_number
            self.drone_min_dist_var.set(str(final_number))

    def execute(self):
        """
        Setting up variables .
        """
        self.var_set_up()

        """
        A label and radio buttons for mode selection .
        """

        # Creating a label .
        tk.Label(self.control_frame, text="Select Action:", font=("Arial", 12, "bold")).pack(pady=10)

        # Creating a variable for holding the selected mode .
        self.my_mode_selection = tk.IntVar()

        # Creating radio buttons for selecting the main mode .
        tk.Radiobutton(self.control_frame, text="Move",        variable=self.my_mode_selection, value=1, command=self.update_mode).pack(anchor=tk.W, pady=5)
        tk.Radiobutton(self.control_frame, text="Delete node", variable=self.my_mode_selection, value=2, command=self.update_mode).pack(anchor=tk.W, pady=5)
        tk.Radiobutton(self.control_frame, text="Delete edge", variable=self.my_mode_selection, value=3, command=self.update_mode).pack(anchor=tk.W, pady=5)
        tk.Radiobutton(self.control_frame, text="Place drone", variable=self.my_mode_selection, value=4, command=self.update_mode).pack(anchor=tk.W, pady=5)

        """
        A frame for entry and slider .
        """
        
        # Creating a label for the frame .
        tk.Label(self.control_frame, text="Select Value:", font=("Helvetica", 12)).pack(anchor=tk.W, pady=(20, 10))

        # Creating a frame that holds slider and entry .
        self.slider_frame = tk.Frame(self.control_frame)
        self.slider_frame.pack(side=tk.TOP, anchor=tk.NW, fill=tk.X, pady=(5, 0))

        # We need to register a command for validation
        vcmd = (self.editor.master.register(self.validate_input_chars), '%S')

        # Creating an entry where we can enter the value directly .
        self.entry = tk.Entry(
            self.slider_frame,
            textvariable=self.entry_var,  # Link to the shared variable
            width=5,
            justify=tk.CENTER,
            font=("Helvetica", 12),
            validate="key",               # Validate on every key press
            validatecommand=vcmd
        )
        self.entry.grid(row=1, column=0, padx=5, pady=(14, 0))

        # Creating a slider .
        self.scaler = tk.Scale(
            self.slider_frame,
            from_=self.min_val,
            to=self.max_val,
            resolution=0.1,
            orient=tk.HORIZONTAL,
            variable=self.slider_var,      # Link to the shared variable
            length=250,                   # Set the length of the slider
            command=self.on_slider_change_update_entry   # Add a command to handle value change
        )
        self.scaler.grid(row=1, column=1, sticky=tk.W, padx=5)

        """
        Creating an error label and updatee button .
        """

        self.error_label = tk.Label(self.slider_frame, relief=tk.SUNKEN, text="VALID", fg="green")
        self.error_label.grid(row=2, column=0, sticky=tk.W, padx=5, pady=(5, 0))

        self.update_button = tk.Button(self.slider_frame, text="Button Label", command=self.update_btn) # tk.Button(self.slider_frame, text="Update")
        self.update_button.grid(row=2, column=1, sticky=tk.W, padx=5)

        """
        Creating widget frame for move mode .
        Plus label and radio buttons .
        """

        # Place multiple widgets inside the widget_frame
        self.widget_frame = tk.Frame(self.control_frame, relief=tk.SUNKEN, borderwidth=2, bg="lightgray")

        # A variable for holding the selected move mode .
        self.move_mode_selection_var = tk.IntVar()

        tk.Label(self.widget_frame, text="Move action ways !", fg="blue").pack(anchor=tk.W, pady=5)
        tk.Radiobutton(self.widget_frame, text="Helper line",         variable=self.move_mode_selection_var, value=1, command=self.move_mode_selection).pack(anchor=tk.W, pady=5)
        tk.Radiobutton(self.widget_frame, text="Copy neighbor coord", variable=self.move_mode_selection_var, value=2, command=self.move_mode_selection).pack(anchor=tk.W, pady=5)
        
        """
        Creating a button for opening a window to save either drone placement in .obj or skeleton in .csv .
        """

        def save_window():
            """
            A function for choosing save mode and saving it .
            """
            SaveSelector(self.editor)

        self.save_button = tk.Button(self.control_frame, text="Save option", command=save_window)
        self.save_button.pack(pady=5)

        """
        Creating an input for the num of drones .
        """

        """"
        Creating an input for min_dist .
        """

        def radio_click():
            """
            A method that gets triggered when a radio button is clicked .
            """
            # Getting selected mode .
            selected_mode = self.choice.get()

            if selected_mode == "drone_num" :
                self.drone_min_dist_frame.pack_forget()

                self.drone_num_frame.pack(anchor=tk.W , fill=tk.BOTH, padx=10, pady=10)#.pack(pady=(20, 0))
                #self.continue_btn.pack(side="top", pady=10)
            else:
                # Hide the label .
                self.drone_num_frame.pack_forget()

                self.drone_min_dist_frame.pack(anchor=tk.W , fill=tk.BOTH, padx=10, pady=10)#.pack(pady=(20, 0))

        self.drone_value_input_frame = tk.Frame(self.control_frame, bg="lightgray")
        self.drone_value_input_frame.pack(anchor=tk.W , fill=tk.BOTH, padx=10, pady=10)

        #self.choice = "drone_num"
        self.choice = tk.StringVar(value="drone_num")

        drone_num_input = ttk.Radiobutton(
            self.drone_value_input_frame, 
            text="Drone number input", 
            variable=self.choice,
            value="drone_num",
            command=radio_click
        )
        drone_num_input.pack(anchor=tk.W, padx=50)

        # Option 2: Choose File
        min_dist_input = ttk.Radiobutton(
            self.drone_value_input_frame, 
            text="Min distance input", 
            variable=self.choice,
            value="min_dist",
            command=radio_click
        )
        min_dist_input.pack(anchor=tk.W, padx=50)

        """
        Creating widgets for drone number input .
        """

        self.drone_num_frame = tk.Frame(self.drone_value_input_frame, bg="lightgray")
        self.drone_num_frame.pack(anchor=tk.W , fill=tk.BOTH, padx=10, pady=10)

        lbl_drone_num = tk.Label(self.drone_num_frame, text="Enter drone number: ")
        lbl_drone_num.pack(padx=10, pady=5)
        
        vcmd = (self.editor.master.register(self.validate_positive_whole_number), '%P')

        self.entry_drone_num = tk.Entry(
            self.drone_num_frame, 
            validate='key',            # Check input on every key press
            validatecommand=vcmd       # The command to execute for validation
        )
        self.entry_drone_num.pack(padx=10, pady=5)

        tk.Button(self.drone_num_frame, text="Submit", command=self.submit_value).pack(pady=10)

        lbl_drone_num = tk.Label(self.drone_num_frame, text="Enter drone number: ")
        lbl_drone_num.pack(padx=10, pady=5)

        self.drone_count_var = tk.StringVar(value=str(self.editor.number_of_drones))
        tk.Label(self.drone_num_frame, textvariable=self.drone_count_var , fg="blue").pack(padx=10, pady=5)

        """
        Creating widgets for drone min dist input .
        """

        self.drone_min_dist_frame = tk.Frame(self.drone_value_input_frame, bg="lightgray")
        #self.drone_min_dist_frame.pack(anchor=tk.W , fill=tk.BOTH, padx=10, pady=10)

        lbl_drone_num = tk.Label(self.drone_min_dist_frame, text="Enter drone min distance: ")
        lbl_drone_num.pack(padx=10, pady=5)
        
        vcmd = (self.editor.master.register(self.validate_min_dist_number), '%P')

        self.entry_min_dist = tk.Entry(
            self.drone_min_dist_frame, 
            validate='key',            # Check input on every key press
            validatecommand=vcmd       # The command to execute for validation
        )
        self.entry_min_dist.pack(padx=10, pady=5)

        tk.Button(self.drone_min_dist_frame, text="Submit", command=self.submit_value_min_dist).pack(pady=10)

        lbl_drone_num = tk.Label(self.drone_min_dist_frame, text="Enter min dist: ")
        lbl_drone_num.pack(padx=10, pady=5)

        self.drone_min_dist_var = tk.StringVar(value=str(self.editor.min_dist))
        tk.Label(self.drone_min_dist_frame, textvariable=self.drone_min_dist_var , fg="blue").pack(padx=10, pady=5)

        """"
        Creating a button for placing drones on the skeleton .
        """

        tk.Button(self.control_frame, text="Switch mode", command=self.editor.switch_mode).pack(pady=10)

        """
        Creating a button for updating drone placement after changing min_dist or/and num_of_drones .
        """

        tk.Button(self.control_frame, text="Update drones", command=self.editor.update_drones).pack(pady=10)

        # Showing drone placement status .
        self.editor.drone_status = tk.StringVar(value="READY!")
        tk.Label(self.control_frame, textvariable=self.editor.drone_status , fg="blue").pack(padx=10, pady=5)

         # Showing drone placement status .
        self.editor.editor_mode = tk.StringVar(value="MODE: SKELETON")
        tk.Label(self.control_frame, textvariable=self.editor.editor_mode , fg="blue").pack(padx=10, pady=5)

        """
        Undo button .
        """

        def undo():
            ed = self.editor
            if ed.modes[ed.mode_id] == "delete_edge":
                # Enter here if we want remove node selection for deleting an edge .

                # Getting node1 and node2 .
                node1 = ed.edge_delete_data["node1"]
                node2 = ed.edge_delete_data["node2"]

                # Check if node1 and node2 are selected .
                if node1 is not None or node2 is not None:
                    # Enter here only when a node is selected .

                    # Resetting self.edge_delete_data .
                    ed.edge_delete_data = {"node1": None, "node2": None} 

                    # Redrawing the two nodes of the edge that was deleted .
                    ed.draw_two_or_one_nodes(node1, node2)
                    
                    # If any node has been selected in this mode then we just want to deselect them and do nothing else .
                    return

                # If there was no selection we perform undo .

            if not ed.undo_list:
                # Enter here if the self.undo_list is empty so that we wouldn't pop an empty list .
                return
            
            # Getting undo dict .
            undo_el = ed.undo_list.pop()

            if undo_el :
                undo_el.undo()
            else :
                print("There is nothing to undo !")

        tk.Button(self.control_frame, text="undo", command=undo).pack(pady=10)

"""

1. When moving node and its neighbor is green after moving green color disappears .

"""