import tkinter as tk
import networkx as nx

import matplotlib.pyplot as plt
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from skimage.morphology import skeletonize
from skimage import filters

import json

# pyinstaller --onefile --windowed --name skeleto many_letter_gui.py

def render_letter(char, font_path, size=250):

    img = Image.new('L', (size, size), color=255)
    draw = ImageDraw.Draw(img)
    font = ImageFont.truetype(font_path, size=int((size//2) * 0.8))

    bbox_a = font.getbbox(char) # returns (x0, y0, x1, y1)
    w, _ = bbox_a[2] - bbox_a[0], bbox_a[3] - bbox_a[1]

    y_adjusted_a = 0

    # Figure out why when we get the graph the b moves a bit up???????????????

    draw.text( ( (size - w) // 2, y_adjusted_a ), char, font=font, fill=0 )

    #draw.text(((size - w_a) // 2, (size - h_a) // 2), char, font=font, fill=0, anchor='lt')

    # img.show()

    # What is the first argument to draw.text() ?
    # Why it is not from the top ?
    return np.array(img) < 128  # binary

def render_letter_with_baseline(char, font_path, size=250):
    """
    size = 200
    char = 'g' # Example character
    font_path = "arial.ttf" # Replace with your font path

    img = Image.new('L', (size, size), color=255)
    draw = ImageDraw.Draw(img)
    font = ImageFont.truetype(font_path, size=int(size * 0.8))

    # Calculate text bounding box (this is still useful for width)
    # For 's' anchor, textbbox or getbbox might return slightly different y values
    # depending on the character, as the anchor 's' focuses on the font's overall baseline.
    bbox = font.getbbox(char)
    w, h = bbox[2] - bbox[0], bbox[3] - bbox[1]

    # Calculate the y-coordinate for the baseline to be vertically centered
    # We want the baseline to be at size // 2
    # When using anchor='ls', the y-coordinate you pass is where the baseline will be.
    y_center_for_baseline = size // 2

    # Draw the text with the 'ls' anchor (left-aligned, baseline at y_center_for_baseline)
    # The x-coordinate still needs to center the text
    draw.text(((size - w) // 2, y_center_for_baseline), char, font=font, fill=0, anchor='ls')

    #return np.array(img) < 128, y_center_for_baseline # binary

    # Draw a line to visualize the baseline
    draw.line((0, y_center_for_baseline, size, y_center_for_baseline), fill=128, width=1) # Gray line for baseline

    draw.line((0, y_center_for_baseline - bbox[1], size, y_center_for_baseline - bbox[1]), fill=128, width=1) # Gray line for baseline

    img.show()
    """

def skeletonize_image(binary):
    skeleton = skeletonize(binary)
    return skeleton

def skeleton_to_graph(skel):
    G = nx.Graph()
    rows, cols = np.nonzero(skel)

    for r, c in zip(rows, cols):
        for dr in [-1, 0, 1]:
            for dc in [-1, 0, 1]:
                if (dr == 0 and dc == 0):
                    continue
                rr, cc = r + dr, c + dc
                if 0 <= rr < skel.shape[0] and 0 <= cc < skel.shape[1] and skel[rr, cc]:
                    G.add_edge((r, c), (rr, cc))
    return G

#Above are functions for creating a graph of nodes from TrueType.
#----------------------------------------------------------------------------------------------
# Below we have a class that encapsulates the working of an editor.

from typing import Optional
from undoing import *
from colors import Color

class Events:
    """

    A class for event hadling :
    -------------------------
    
    1. On pressed = move, delete and panning ,
    
    2. Dragging ,

    3. On release .

    """

    def on_press(self, event):            
        """ A function that gets called when a click happens . """

        if self.no_adjustment and False:
            return

        # Transitioning coordinates from canvas to layout .
        x, y = self.to_layout_coords(event.x, event.y)

        # Initilizing variables .
        closest_node = None
        min_dist = float("inf") # Stores the smallest distance between the cursor and any node .
        radius_to_layout = self.init_node_radius / self.unit_for_x

        #self.init_node_radius = self.radius_to_unit*self.unit_for_x 
        #radius_to_layout = self.radius_to_unit

        # it is only for x. When we transfer to canvas y radius is not the same as x radius.
        # We could set unit for x and y the same .
        # 1. In our case the circle is longer over y . It becomes an elipse .

        # 2. Let's say unit x is 9 and unit y is 10.
        # 3. We want to check if points away from top, bottom, right and left align ?
        # 4. we can check for vectors that come out of the middle into the curcor and check if they are within the elipse .

        for node, (nx, ny) in self.pos.items():
            # The distance is in terms of layout coordinates .
            dist = ((nx - x)**2 + (ny - y)**2)**0.5

            # Checking if the cursor is within a node and we pick a node which's center is closest to the cursor .
            if dist <= radius_to_layout and dist < min_dist:
                closest_node = node
                min_dist = dist

        if closest_node is not None:
            #self.modes = ["move", "delete_node", "delete_edge"]
            #self.mode_funcs = [self.move, self.delete_node, self.delete_edge]
            #self.mode_id = 0

            # Based on the mode we are going to call a mode specific function .
            #if self.modes[self.mode_id] != "delete_edge":
            self.mode_funcs[self.mode_id](closest_node, event)
            #else:
            # The mode where we delete and edge.

            """
            
            1. Create a function that colors the nodes that should definitely have a drone placed at . DONE!!!!!!!!!!
            2. Also, I should be able to deselect it . DONE!!!!!!!!!!
            3. There should be a list where we store these nodes . DONE!!!!!!!!!!
            4. We should be able to select this mode . DONE!!!!!!!!!!
            5. Have a proposal of such nodes in the beginning such as endpoint and junction .

            elf.modes = ["move", "delete_node", "delete_edge", "place_drone"]
            self.mode_funcs = [self.move, self.delete_node, self.delete_edge, self.place_drone]
            self.mode_id = 0

            """

            """
            
            1. Select two nodes and change their colors . DONE!!!!

            1.1 If we click at the blank space reset . I don't know if need it????
            1.2 If we click at selected node it gets reset . DONE!!!!
            1.3.1 Check if two nodes enclose and edge , DONE!!!!
            1.3.2 If the first node has no outgoing edges don't select it . DONE!!!!
            1.4 If 2 nodes selected don't allow selection . DONE!!!!
            1.5 If we want to deselect both we can press backspace . DONE!!!!
            1.6 When panning I want to keep the color of the nodes that are around the edge . DONE!!!!

            2. Press 'Enter' and the edge disappears and gets added to self.undo_list . DONE!!!!

            3. If we undo and we have selected nodes at the same time, deselect them and undo the action .
                If there are selected nodes the first undo is going to remove selection and the next selection is going
                to undo the action . DONE!!!!

            """

            #self.mode_funcs[self.mode_id](node1, node2, event)
        else:
            # Enter here if no node has been selecte .
            # If we enter here we start panning .

            # Saving the cursor's coordinates in the canvas .
            # Other parts of self.drag_data dict are not needed .
            self.drag_data["x"] = event.x
            self.drag_data["y"] = event.y

    def place_drone(self, node, event):

        if self.no_adjustment:
            # Doesn't let us add drones when we are in 'drone' mode.
            # That should happen in 'skeleton' mode .
            return

        if node in self.placed_drones:
            # If the node was selectd then deselect it .
            #self.place_drone.remove(node)

            self.placed_drones.remove(node)

            # Delete the node and draw a new node .

            #self.redraw_node(self, node, [], color='skyblue')
            self.draw_create_node(node)
        else:
            node1 = self.edge_delete_data["node1"]
            node2 = self.edge_delete_data["node2"]

            if node == node1 or node == node2:
                # Checking if the node is currently used to delete and edge .
                return
            
            self.placed_drones.append(node)
            self.draw_create_node(node, color=Color.GREEN)
        
    def delete_edge(self, node, event):
        """ A function that helps working with edges. Edge is defined by the two nodes it connects . """

        # The first step is to check if the node is selected .
        node1 = self.edge_delete_data["node1"]
        node2 = self.edge_delete_data["node2"]

        for n in [(node2, "node2"), (node1, "node1")]:
            if node == n[0]:
                self.draw_create_node(node)

                # Remove the node from self.edge_delete_data .
                self.edge_delete_data[n[1]] = None

                # Once we have deselected the node we leave the function .
                return
            
        """
        if node == node2:
            # If there is node2 then we have that there was node1 .
            self.draw_create_node(node, delete=True)

            # Remove the node from self.edge_delete_data .
            self.edge_delete_data["node2"] = None

            # Once we have deselected the node we leave the function .
            return
        
        if node == node1:
            # If there is node2 then we have that there was node1 .
            self.draw_create_node(node, delete=True)

            # Remove the node from self.edge_delete_data .
            self.edge_delete_data["node1"] = None

            # Once we have deselected the node we leave the function .
            return
        """

        #self.edge_delete_data = {"node1": None, "node2": None, "deleted": False}
        # Check if the node has outgoing edges .
        has_edge = False
        # We want to check if there is at least one  out-going edge .
        for u, v in self.edge_widgets.keys():
            if u == node or v == node:
                # Enter here if there is an edge that goes out of the node .
                has_edge = True
                # Once we know that thre is at least one edge we break out of the for loop .
                break
        
        if not has_edge:
            # Enters here if there was no edge .
            # That means that we don't select this edge .
            return
        # Skips the if statement if there is at least one edge that goes out of the node .

        # Get the node1 from data and check if there is already one node .
        node1 = self.edge_delete_data["node1"]
        if node1 is None:
            # If there is no node selected yet then select the node we just clicked on .
            self.edge_delete_data["node1"] = node

            # Redrawing the node with color red .
            self.draw_create_node(node, color=Color.RED, delete=True)

            # Leave because we have added the first node .
            # print(self.edge_delete_data["node1"])
            return
        
        # Getting node2 of the edge .
        """
        node2 = self.edge_delete_data["node2"]
        if node2 is None:
            # Check if there is an edge between the node1 and node .
            if ( (node1, node) in self.edge_widgets ) or ( (node, node1) in self.edge_widgets ):
                # Get in here if there is a node that can be selected .
                self.edge_delete_data["node2"] = node
                # Redrawing the node with color red .
                self.draw_create_node(node, color='red', delete=True)
        """
        
        # Getting node2 of the edge .
        node2 = self.edge_delete_data["node2"]
        if ( node2 is None ) and ( ( node1, node ) in self.edge_widgets ) or ( ( node, node1 ) in self.edge_widgets ) :
            # Get in here if there is a node that can be selected .
            self.edge_delete_data["node2"] = node
            # Redrawing the node with color red .
            self.draw_create_node(node, color=Color.RED, delete=True)

        """
        
        1. We could not draw red node but add node to self.edge_delete_dat["node2"] .!!!!!!!!!!!!!!!! DONE!!!!!!!!!!
        
        """


    def delete_node(self, node: int, event):
        """ This function gets called when we want to delete a node and its edges . """
        # Delete the node from canvas and widget list and self.pos[] .
        # Plus delete edges that go from this node .
        self.canvas.delete(self.node_widgets[node])
        del self.node_widgets[node]
        
        saved_pos = self.pos[node]
        del self.pos[node]

        edges_to_rem = [] # A list for keys of edges to be removed .

        for u, v in self.edge_widgets.keys():
            # Going through all the edges and saving only edges that have closest_node at one end .
            if u == node or v == node:
                # Remove the edge from canvas .
                self.canvas.delete(self.edge_widgets[(u, v)])

                # We don't need to chekc if (u, v) is in self.edge_widgets dict because in for loop we already go over edges that are present in the dict .
                edges_to_rem.append((u, v))

        # We do this because if we remove the edge as we traverse through self.edge_widgets dict then if another edge that needs to be removed is right after it
        # then it is going to be skipped because when you remove and edge the next edge gets in the place of removed. So when we go ahead we start from the edge 
        # that was put in place of the removed one and at the next step we go to the edge after this edge thus we skip it .
        for u, v in edges_to_rem:
            del self.edge_widgets[(u, v)]

        #class UndoOperation:
        #    pass
        """  
        class UndoNodeDel: #(UndoOperation):
            def __init__(self, node, edges, saved_pos):
                self.node = node
                self.edges = edges
                self.saved_pos = saved_pos
            
            def undo(self):
                pass
        """

        # Saving the data for the undo .
        # 1. Potentially add self.pos[node] because if we don't save then we only have graph data 
        # and that doesn't include the modifications we applied while moving the node .
        #undo = {"type": "delete_node", "node": node, "edges": edges_to_rem, "pos": saved_pos}
        undo = UndoNodeDel(self, node, edges_to_rem, saved_pos, (node in self.placed_drones) )
        self.undo_list.append(undo)

        # Setting 'deleted' in self.drag_data to True. That indicates that there was a delete .
        self.drag_data["deleted"] = True

        # If node is 
        if node in self.placed_drones:
            self.placed_drones.remove(node)
            #del self.place_drone[node]

    def move(self, node, event):
        """ This function gets called when we want to move a node. """

        # Saving the id of the node we pressed at .
        self.drag_data["node"] = node

        # Initilizing a list where we are going to store edges .
        # An edge is described by ids from two nodes that the edges connects .
        edges = [] 
        #for u, v in self.graph.edges():
        for u, v in self.edge_widgets.keys():
            # Going through all the edges and saving only edges that have closest_node at one end .
            if u == node or v == node:
                edges.append((u, v))
        self.drag_data["edges"] = edges

        # Saving the cursor's coordinates in the canvas .
        self.drag_data["x"] = event.x
        self.drag_data["y"] = event.y

        # Coords before any movement .
        coords = self.pos[node]
        
        # Updating node's coordinates in self.pos so that everythin would be in sync .
        self.pos[node] = self.to_layout_coords(event.x, event.y)

        # Update node's idea so that the node would be centerd at the cursor .
        self.redraw_node(node, self.drag_data["edges"], color=Color.RED)

        # Save the position before moved .
        #undo = {"type": "move", "node": node, "edges": self.drag_data["edges"], "coords": coords}
        undo = UndoMove(self, node, self.drag_data["edges"], coords)
        self.undo_list.append(undo)

    def on_drag(self, event):
        """ A function that gets called when dragging event happens. """

        if self.no_adjustment and False:
            return

        #print(self.drag_data["deleted"])
        # There is an error because we don't adjust self.drag-data when delte happens so pan doesn't work properly .
        # !!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!
        # 1. We can check if delete has happened as in if a node has been delted .
        # 2. We eneter here only after click. So, we can check if there was a delete then we do nothing.
        #    But if there was no delete then we clicked on an empty space .
        # self.drag_data = {"deleted": False, "node": None, "edges": [], "x": 0, "y": 0}
        # DONE!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!

        #if self.modes[self.mode_id] == "delete_node" and self.drag_data["deleted"]:
        if self.drag_data["deleted"]:
            # 1. If the mode is delete then drag should have zero influence ,
            # because when we click the node gets removed and we don't need to anything more .
            # 2. We can be in delete mode but we still have panning .
            # 3. When release self.drag_data["deleted"] becomes False .
            return
        
        # Getting selected node's id .
        node = self.drag_data["node"]
        if node is not None:
            # If a node has been selected apply changes to it .
            
            # Updating cursor's coords in the self.drag_data dict .
            self.drag_data["x"] = event.x
            self.drag_data["y"] = event.y


            # Updating the layout coordinates of the node .
            self.pos[node] = self.to_layout_coords(event.x, event.y)

            # Redraw the node we have moved .
            self.redraw_node(self.drag_data["node"], self.drag_data["edges"], color=Color.RED)
        else:
            # Gets here if node is None .
            # Enter here if no node has been selected . This is the case of panning .
            # Getting the dx and dy from the cursor. We apply to the whole graph via self.offset[] .
            dx = event.x - self.drag_data["x"]
            dy = event.y - self.drag_data["y"]

            self.drag_data["x"] = event.x
            self.drag_data["y"] = event.y

            self.offset[0] += dx
            self.offset[1] += dy

            """
            
            I think the error is here !!!!!!!!!!!!!!!!!!!!!!!!!!

            """

            # Redraw graph only from widgets .
            print("------------")
            self.draw_graph_from_widgets()

            # Here we need the graph to be drawn with green nodes .

    def on_release(self, event):
        """ A function that gets called on release of the cursor. """

        if self.no_adjustment:
            return

        if self.drag_data["node"] is None:
            # When panning or deleting happens . In this case we don't have node in self.drag_data .
            self.drag_data = {"deleted": False, "node": None, "edges": [], "x": 0, "y": 0}
            return

        # Redraw node because the node curretly selected is red but we want it to get to the original color .
        self.draw_create_node(self.drag_data["node"])

        self.drag_data = {"deleted": False, "node": None, "edges": [], "x": 0, "y": 0}

        # Resetting self.drag_data .
        #self.drag_data["node"] = None
        #self.drag_data["edges"] = []

        #self.drag_data = {"deleted": False, "node": None, "edges": [], "x": 0, "y": 0}
    """
    def update_mode(self):
        if self.my_mode_selection == 1:
            self.my_label.pack(pady=10)
        else:
            # Hide the label
            self.my_label.pack_forget()
    """

class Drawing:
    """

    A class for drawing methods :
    -----------------------------

    1. Drawing networkx graph ,

    2. Drawing from widgets ,

    3. Redraw a single node plus edges, 
        3.1 can change color of the redraw node ,
        3.2 We can ser if the node and edges need to be delted before redrawn ,
        3.3 Redrawing only node ,

    4. Zooming ,

    5. Translating from layout to canvas coords and vice verse .

    """

    def draw_graph(self):
        """ A function that draws the graph from the self.graph() """

        # Deleting all the canvas elements.
        self.canvas.delete("all")

        # Draw edges
        for u, v in self.graph.edges():
            # Getting coordinates of the two points the define the edge .
            x1, y1 = self.to_canvas_coords(*self.pos[u])
            x2, y2 = self.to_canvas_coords(*self.pos[v])
            
            # Drawing a line .
            line = self.canvas.create_line(x1, y1, x2, y2, fill='gray')

            # Saving the line object .
            self.edge_widgets[(u, v)] = line

        # Draw nodes
        self.node_widgets = {}
        for node in self.pos.keys():
            #self.draw_create_node(node, delete=False)
            if node in self.placed_drones:
                # Only colors if these nodes are in placed_drones[] and not selected to delete edge .
                self.draw_create_node(node, delete=False, color=Color.GREEN)
            else:
                self.draw_create_node(node, delete=False)

    def draw_graph_from_widgets(self):
        """ A function for drawing a graph from widget dicts . """

        # Deleting all the canvas elements.
        self.canvas.delete("all")

        """"
        
        1. We should check if edge_widgets have the right keys . DONE!!!!!!!!!!
        2. Check if nodes are drawn correctly .
        
        """

        edge_pos = self.pos
        if self.no_adjustment :
            """ Enter here if we are in 'drones' mode . """
            print("We are in no adjustment! ")

            edge_pos = self.skeleton_node_pos
            pass

        # Draw edges
        for u, v in self.edge_widgets.keys():
            x1, y1 = self.to_canvas_coords(*edge_pos[u])
            x2, y2 = self.to_canvas_coords(*edge_pos[v])

            line = self.canvas.create_line(x1, y1, x2, y2, fill='gray')
            
            self.edge_widgets[(u, v)] = line

        # Draw nodes
        self.node_widgets = {}
        for node in self.pos.keys():
            # self.edge_delete_data = {"node1": None, "node2": None, "deleted": False}
            # Extracting node id from self.edge_delete_data .
            node1 = self.edge_delete_data["node1"]
            node2 = self.edge_delete_data["node2"]

            if node == node1 or node == node2:
                # Checking if node is node1 or node2. If it is then we color it to keep the selection seen .
                self.draw_create_node(node, delete=False, color=Color.RED)
            elif node in self.placed_drones:
                """
                
                When undoing we probably don't add green node back to placed drones .
                
                """
                # Only colors if these nodes are in placed_drones[] and not selected to delete edge .
                self.draw_create_node(node, delete=False, color=Color.GREEN)
                print("green")
            else:
                self.draw_create_node(node, delete=False)
    
    def redraw_node(self, node, edges, color=Color.DEFAULT, delete=True):
        """ A function for redrawing a single node and its edges. """

        # Going over all the edges .
        for u, v in edges:
            # Removing the edge from canvas .
            """
            if delete:
                self.canvas.delete(self.edge_widgets[(u, v)])

            # Getting coordinates of the updated edge .
            x1, y1 = self.to_canvas_coords(*self.pos[u])
            x2, y2 = self.to_canvas_coords(*self.pos[v])

            line = self.canvas.create_line(x1, y1, x2, y2, fill='gray')
            self.edge_widgets[(u, v)] = line
            """
            self.draw_create_edge(u, v, delete=delete)

            """

            * We need to allow there to be correct green color for the neighbors ! and delete True . DONE!!!!!!!!!

            * When clicked and released green disappears .

            """

            # If the node is not the node that is being redrawn .
            if u != node:
                self.draw_create_node(u)
            else:
                self.draw_create_node(v)

        # Adding the node that is being redrawn to the canvas .
        self.draw_create_node(node, color=color, delete=delete)

    def draw_create_edge(self, node1, node2, delete=True):
        """ A method that works with deleting just an edge . """

        # Removing the edge from canvas .
        if delete:
            self.canvas.delete(self.edge_widgets[(node1, node2)])

        # Getting coordinates of the updated edge .
        x1, y1 = self.to_canvas_coords(*self.pos[node1])
        x2, y2 = self.to_canvas_coords(*self.pos[node2])

        #print(f"x1: {x1}, y1: {y1}")

        line = self.canvas.create_line(x1, y1, x2, y2, fill='gray')
        self.edge_widgets[(node1, node2)] = line

    def draw_create_node(self, node, color=Color.DEFAULT, delete=True) -> None:
        """ A method that draws a new node and if needed deletes the existing node . 
        
        Args:
            node (int): The node that we want to perform manipulations on .
            color (Color): The color for the node that is going to be drawn .
            delete (bool): Boolean that tells the method to either delete existing node or not .
        
        Returns:
            None: This function returns nothing it only draws a node on canvas .
        """

        # Deleting a node if delete is True.
        if delete:
            # Checking if node is a correct id in self.node_widgets .
            assert node in self.node_widgets, " Wrong node id ! "

            # Deleting the node from canvas .
            self.canvas.delete(self.node_widgets[node])
        
        # Checkinbg if inputs are of correct type .
        #assert isinstance(node, int), "Node is not int !"
        assert node != None, "Node is not defined!"
        assert isinstance(delete, bool), "Delete is not a boolean!"

        # Checking if color is chosen from allowed colors .
        assert color in Color
        
        # Here we check if the node is in placed node list and if it is set color to GREEN .
        # Next if the node is red then nothing should change because if node is red then we set it somewhere
        # before in logic .
        if node in self.placed_drones and color != Color.RED:
            color = Color.GREEN

        # Adding the node that is being redrawn to the canvas .
        x, y = self.to_canvas_coords(*self.pos[node])

        # Getting the radius for the oval .
        rx = self.init_node_radius * self.scale
        ry = self.init_node_radius * self.scale

        # Drawing an oval that represents the node .
        oval = self.canvas.create_oval(
            x - rx, y - ry,
            x + rx, y + ry,
            fill=color.value, outline='black'
        )
        
        # Saving just created oval .
        self.node_widgets[node] = oval

    def place_node(self, n: int) -> None:
        """ A method that places a node with coloring based on whether the node is a placed drone or not .
        
        Args:
            n (int): The node we want to draw .

        Returns:
            None: This function returns nothing it only draws a node .
        """
        
        # Validating if the node is in self.placed_drones .
        if n in self.placed_drones :
            # If the node is a placed node then color it green .
            self.draw_create_node(n, color=Color.GREEN)
        else :
            # If the node is not a placed node then leave it to the default color .
            self.draw_create_node(n)
    
    #from typing import Optional

    def draw_two_or_one_nodes(self, n1: int, n2: int) -> None :
        """ A method for drawing a node or two nodes based on if a node is in placed drones . 
        
        Args: 
            n1 (int): 
                Id for the first node to be drawn .
            n2 (int): 
                Id for the second node to be drawn . 
                Can be defined as None if want only the first drawn .
        
        Returns:
            None: This function only draws one or two nodes .
        """

        # Validating if n1 is an integer .
        #assert isinstance(n1, int), "The first node is not an integer . "

        # Placing the first node .
        self.place_node(n1)

        # Validating if the second node is None or not .
        if n2 is None :
            # If the second node doesn't exist then leave the function .
            return
        
        # Validating if n2 is an integer .
        #assert isinstance(n2, int), "The second node is not an integer . "
        
        # Placing the second node .
        self.place_node(n2)

    def zoom(self, event):
        """ A function that enables zooming . """

        if self.no_adjustment and False:
            return
        
        # Zoom in or out
        factor = 1.1 if event.delta > 0 else 0.9

        # Find layout coordinates under the cursor BEFORE zoom
        layout_x, layout_y = self.to_layout_coords(event.x, event.y)

        self.scale *= factor
        # Recompute offset (e.g. margin) so that layout_x,y stays under cursor
        canvas_x_new, canvas_y_new = self.to_canvas_coords(layout_x, layout_y)

        self.canvas.scale("all", event.x, event.y, factor, factor)

        # Adjust margin or offset so the new canvas_x matches the original cursor x.
        dx = event.x - canvas_x_new
        dy = event.y - canvas_y_new

        self.offset[0] += dx
        self.offset[1] += dy

    def to_canvas_coords(self, x, y):
        """Convert from normalized layout to canvas coords"""

        canvas_x = ( x - self.min_x ) * self.unit_for_x * self.scale + self.offset[0] + self.margin
        canvas_y = ( y - self.min_y ) * self.unit_for_y * self.scale + self.offset[1] + self.margin

        return canvas_x, canvas_y

    def to_layout_coords(self, x, y):
        """Convert from canvas to layout coords"""

        layout_x = (x - self.margin - self.offset[0])/(self.unit_for_x*self.scale) + self.min_x
        layout_y = (y - self.margin - self.offset[1])/(self.unit_for_y*self.scale) + self.min_y

        return layout_x, layout_y

class GraphEditor(Events, Drawing):
    def __init__(self, master, skeleton_graphs, space_after_index, num_of_drones=30, load_from_file=None, blender_file=None, load_into=None, height=500):
        self.master = master
        self.graphs = skeleton_graphs
        
        # Initial width and height just to get the smallest unit .
        self.width = 1500
        self.height = 1000

        self.number_of_drones = num_of_drones
        self.min_dist = 2.2

        """
        self.width = 1000
        self.height = 1000

        self.canvas = tk.Canvas(master, width=self.width, height=self.height, bg='white')
        self.canvas.pack(fill=tk.BOTH, expand=True)
        """

        self.node_widgets = {}  # node -> canvas oval object
        self.edge_widgets = {}  # edge -> canvas line object
        #self.node_to_color = {} # node -> color of the node

        self.radius_to_unit = 0.3 # Ratio to get radius from unit .
        #self.init_node_radius = 3 # Radius of the circle ( node ) in canvas pixels. 
        #self.init_node_radius = self.radius_to_unit*self.unit_for_x # Radius of the circle ( node ) in canvas pixels .
        
        self.drag_data = {"deleted": False, "node": None, "edges": [], "x": 0, "y": 0}
        self.edge_delete_data = {"node1": None, "node2": None} # , "deleted": False}

        self.scale = 1.0      # Zoom factor (starts at 1.0)
        self.offset = [0.0, 0.0]  # Pan offset in canvas coords [x_offset, y_offset]

        self.margin = 50 # Setting margin for the space where we are going to draw the graph .
        self.min_dist = 2.2 # Minimum distance between drones .


        """
        
        Create a slider for going over different heights of letters . Do we need that ?
        
        """

        import os

        self.file_name = load_from_file # "many_letter_g.json" .
        self.save_file_name = load_into
        self.blender_file = blender_file # File name for storing vertices and faces in blender acceptable way .
        self.placed_drones = []
        
        """"""
        self.master.title("skeletO GUI")

        """
        
        1. Get the width of the screen and the half of it .
        
        """

        h = 0, 0
        #layout_height = 0.0
        if self.file_name and os.path.isfile(self.file_name) and False: # check if the file path was given and it exists .
            with open(self.file_name,'r') as f:
                data = json.load(f) # Loading data from the file.

                height_px = data["height"] 
                unit = data["unit_for_x"]
                
                self.master.geometry(str(self.width)+"x"+str(int(height_px)))

                """
                
                1. change layout height here in the case of no file. 

                2. change control frame width .

                3. space character needs special trearment .

                4. circular shape needs specail treatment like '0'. Place the point anywhere we want and then do the same we did with non-circular shape.

                5. transform layout coords into .obj file with vertices and edges . DONE!!!!!!!!!

                6. Get the width for the whole master right .

                """

                layout_height = ( height_px - 2*self.margin )/unit

                #self.slider_var = tk.DoubleVar(value=layout_height)  # For the Scale widget
                #self.entry_var = tk.StringVar(value=str(self.slider_var.get())) # For the Entry widget
        elif False :
            self.master.geometry(str(self.width)+"x"+str(height))

            """"
            
            1. Calculate layout height from graphs if we don't have a file .

            2. Also, check if there is no file or graphs then show an error .
            
            """

            layout_height = 50.0
        
        def create_frames(self):
            """
            Main frame and two frames withing the main frame that are control and canvas frames .
            """

            # Create a main frame to hold both the control panel and the canvas .
            self.main_frame = tk.Frame(self.master)
            self.main_frame.pack(fill=tk.BOTH, expand=True)

            # --- Left Panel for Checkboxes (Controls) ---
            self.control_frame = tk.Frame(self.main_frame, width=600, relief=tk.RAISED, borderwidth=1)
            self.control_frame.pack(side=tk.LEFT, fill=tk.BOTH, padx=10, pady=10)

            # --- Right Panel for Canvas ---
            self.canvas_frame = tk.Frame(self.main_frame, bg="white", relief=tk.SUNKEN, borderwidth=1)
            self.canvas_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=10, pady=10)

        create_frames(self)

        """
        
        1. Figure out circular shapes and space bar .
        2. Before entering the gui allow to select either file_name or a symbol sequence . DONE!!!!!!!!!
        2.1. Allow to input the amount of drones that need to be placed . DONE!!!!!!!!!
        3. When saving allow both .obj and .csv . DONE!!!!!!!!!

        . Flip around the letters in .obj

        ----

        4. Extra skeleton adjustment features .
        5. Improve drone placemetn algo .

        """

        """
        # Create a main frame to hold both the control panel and the canvas .
        self.main_frame = tk.Frame(self.master)
        self.main_frame.pack(fill=tk.BOTH, expand=True)

        # --- Left Panel for Checkboxes (Controls) ---
        self.control_frame = tk.Frame(self.main_frame, width=600, relief=tk.RAISED, borderwidth=1)
        self.control_frame.pack(side=tk.LEFT, fill=tk.BOTH, padx=10, pady=10)

        # --- Right Panel for Canvas ---
        self.canvas_frame = tk.Frame(self.main_frame, bg="white", relief=tk.SUNKEN, borderwidth=1)
        self.canvas_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=10, pady=10)
        """

        #blender_file=None, load_into=None,

        circular_drone_placement = []

        if load_from_file and os.path.isfile(self.file_name): # check if the file path was given and it exists .
            with open(self.file_name,'r') as f: # Opening the file where digits are stored.
                print("Loading from file!")
                data = json.load(f) # Loading data from the file.

                nodes = data["nodes"]
                edges = data["edges"]

                # Storing placed drones .
                self.placed_drones = []

                for n in data["placed_nodes"]:
                    self.placed_drones.append(str(n))

                # Getting unit size from the file .
                self.unit_for_x = data["unit_for_x"]
                self.unit_for_y = data["unit_for_y"]

                self.min_x = data["min_x"]
                self.min_y = data["min_y"]

                #print(f"self.min_x: {self.min_x}")
                #print(f"self.min_y: {self.min_y}")

                self.width = data["width"]
                self.height = data["height"] # Or use height from inputs !!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!

                self.layout_height = (self.height-2*self.margin)/self.unit_for_y

                print(f"height: {self.layout_height}")

                # Getting the scale for layout coords to get the right height .

                """
                I don't need this because it messes up the whole logic .
                """
                self.scale_layout = 1.0
 
                # We need to multiply every

                #self.width = 2*self.margin + self.width*self.scale_layout*self.unit_for_x
                #self.height = 2*self.margin + self.new_height*self.unit_for_y

                # Getting radius size .
                self.init_node_radius = self.radius_to_unit*self.unit_for_x # Radius of the circle ( node ) in canvas pixels .

                # Creating canvas .
                self.canvas = tk.Canvas(self.canvas_frame, height=self.height, bg='white')
                #self.canvas = tk.Canvas(self.canvas_frame, bg='white')
                self.canvas.pack(fill=tk.BOTH, expand=True)

                # Initilizing self.pos with an empty dict .    
                self.pos = {}
                # To draw lines properly we need to load up self.pos fully first because.
                # if we don't we are going to need check if the both nodes of the edge are part of self.pos
                # and that is more complicated because on top of loading self.pos[] we do checking .
                y_max = 0.0
                for k, v in nodes.items():
                    # Extracting coordinates for each node .
                    self.pos[k] = (self.scale_layout*int(v['x']), self.scale_layout*int(v['y']))
                    #self.pos[k] = (int(v['x']), int(v['y']))

                    if ( self.pos[k][1] - self.min_y*self.scale_layout ) > y_max:
                        y_max = self.pos[k][1] - self.min_y*self.scale_layout

                print(f"y_max: {y_max}")

                G = nx.Graph() # Creating a graph that stores the skeleton .

                # First draw lines that is edges .
                for edge in edges:
                    G.add_edge(edge["node1"], edge["node2"]) # Adding the edge to the graph .

                    # Drawing an edge
                    self.draw_create_edge(edge["node1"], edge["node2"], delete=False)

                self.graph = G

                # Then draw circles on top of these edges .

                # Extracting nodes positions .
                for k in nodes.keys():
                    # Getting a graph from 
                    #self.node_widgets[k]
                    self.draw_create_node(k, delete=False)

                """
                junctions = [n for n in self.graph.nodes if G.degree[n] > 2 ]

                endpoints =  [n for n in self.graph.nodes if G.degree[n] == 1 ]

                for node in self.node_widgets.keys():
                    # Going over every node .

                    if node not in junctions and node not in endpoints:
                        # Checking if node is either a junction or an endpoint .
                        # If it is, then we don't enter if statement .
                        continue
                    
                    self.placed_drones.append(node) # Adding the node to placed drones .
                    self.draw_create_node(node, color='green') # Redrawing the node to show that it is a placed drone .
                """

                """
                
                1. Find end points and junctions via graph or some other method. DONE!!!!!!!!!!
                2. Adjust the self.graph . DONE!!!!
                3. Color these points 'green' . DONE!!!!!!!!!!
                
                """


                # We have that unit for x and y are different !!!!!!!!
                # Isn't it true that because of that when we switch from canvas to layout we get that circles squeeze .
                # Shouldn't we get radius ratio for both x and y ?



                # Figure out maybe use float when saving??????????????????

                # 1. Add widgets

                # 2. Draw from widgets and not from graph .

                # 3. Maybe change how edges are encoded in self.pos[] instead of a tuple a string .
        else:
            # Creating mapping from new_id to old id and vice versa !!!!
            new_id = 0
            mapping_G_new_to_old = {}
            #is_first = True
            new_graphs = [] # Holds reindexed graphs .
            #x_diff = 0.0
            #norm = 0.0
            last_max = 0.0
            
            #space_after_index
            for i, graph_element in enumerate(self.graphs):
                #print(f"i - {i}")

                #print(f"element")
                graph = graph_element[1]

                xs = [node[1] for node in graph.nodes()]
                #ys = [node[0] for node in graph.nodes()]

                min_x = min(xs)
                max_x = max(xs)

                #x_diff = 0.0
                #if is_first and False :
                #    x_diff += max_x - min_x + self.min_dist

                """
                if is_first:
                    is_first = False
                else:
                    norm = -min_x
                """
                
                #min_y = min(ys)
                #max_y = max(ys)
                # Sākotnējais plus pirmais burts plus otrā burta koordinātes .

                #first_node = graph.nodes[0]
                first_node = list(graph.nodes())[0]
                neighs = [n for n in graph.neighbors(first_node)]
                neighs.pop()

                prev_node = first_node
                while len(neighs) == 1:
                    current_node = neighs[0]
                    neighs = [n for n in graph.neighbors(current_node) if n != prev_node]

                    prev_node = current_node

                    if len(neighs) != 1:
                        break

                    if neighs[0] == first_node:
                        circular_drone_placement.append(new_id)
                        break

                mapping_G_old_to_new = {}
                print(f"min_x - {min_x}")
                for old_node in graph.nodes():
                    mapping_G_old_to_new[old_node] = new_id # This is used only for relabeling .
                    #mapping_G_new_to_old[new_id] = [ old_node[1] """ -min_x """ + last_max, old_node[0] ] # this is one used after relabaling of all teh graphs .
                    mapping_G_new_to_old[new_id] = [ last_max + ( old_node[1] - min_x ), old_node[0] ] # this is one used after relabaling of all teh graphs .

                    new_id += 1

                print(f"Length: {len(mapping_G_new_to_old.keys())}")

                # This graph has the new labels .
                # To map them back we can use mapping_G_new_to_old .
                graph_reindexed = nx.relabel_nodes(graph, mapping_G_old_to_new)

                new_graphs.append(graph_reindexed)

                # 1. Swap previous graph for !!!!!!!!!!!! Change in self.graphs the graph for reindexed_graph .
                # Maybe uniong the graphs .

                # 2. Add difference to the following letters so that they would follow each other . !!!!!!!!
                # 2.1 We need to start adding after we done with the very first letter .

                # 3. We want mapping_G_new_to_old to the correct coordinates because letter graph's overlap .

                #is_first = False
                # Calculates the distance from the beginnning of the previous letter to the next letter plus minimum distance .
                # x_diff += max_x - min_x + self.min_dist
                if i in space_after_index:
                    #print(i)
                    last_max += ( max_x - min_x + 20.0 )
                else:
                    last_max += ( max_x - min_x + self.min_dist )
            
            self.graph = nx.union_all(new_graphs)

            print(f"Post length: {len(self.graph.nodes())}")

            self.pos = {node: (mapping_G_new_to_old[node][0], mapping_G_new_to_old[node][1]) for node in self.graph.nodes()}

            ####################

            """
            reindexed_graphs = []
            start_id = 0
            for graph in self.graphs :
                reindexed_graph = nx.convert_node_labels_to_integers(graph, first_label=start_id, ordering='default')
                reindexed_graphs.append(reindexed_graph)

                start_id = reindexed_graph.numer_of_nodes()

            combine_graph = nx.union_all(reindexed_graphs)

            self.pos = {node: (node[1], node[0]) for node in self.graph.nodes()}
            """

            # I need to change it but keep coordinates !!!!!!!!!

            """
            node_id = 0
            for letter, skeleton in self.graphs :
                #self.pos = {node_id: (node[1], node[0]) for node in skeleton.nodes()}
                
                
                #new_positions = {}
                #for node in skeleton.nodes() :
                #    new_positions[node_id] = [node[1], node[0]]
                #    node_id += 1
                

                xs = [x for x, _ in new_positions.values()]
                ys = [y for _, y in new_positions.values()]

                min_x = min(xs)
                max_x = max(xs)
                min_y = min(ys)
                max_y = max(ys)

                x_diff = max_x - min_x + 2.2
                
                for k, v in new_positions.items():
                    new_positions[k] = (new_positions[k][0] + x_diff, new_positions[k][1])
            """

            # Maybe change it into one value starting from 0 or 1 so it would be easier to add new nodes !!!!!!!!!!!!!!!!!!!!!!!

            #Getting all the x and y values.
            xs = [x for x, y in self.pos.values()]
            ys = [y for x, y in self.pos.values()]

            # Getting min and max for both x and y which we are going to use to calculate one unit from self.pos {} into canvas pixels .
            self.min_x = min(xs)
            self.max_x = max(xs)
            self.min_y = min(ys)
            self.max_y = max(ys)

            print("------------------")
            print(f"min_x: {self.min_x}")
            print(f"max_x: {self.max_x}")

            """
            
            Maybe we need to predefine unit for both x and y.

            1. We choose the  height of a letter let's say 500px .
            2. Then we calculate height in layout units .
            3. Then we calculate how big should be unit to get 500px . It can be done for any height basically for any (x)px .
            
            """

            self.height = height # Could change based on user input .
            self.layout_height = self.max_y - self.min_y

            #print(self.layout_height)

            # The actual calculations of the unit .
            # We make unit for x and y to be equal so that circles in the layout to circles in the canvas would translate properly .
            self.unit_for_y = ( self.height - 2*self.margin ) / ( self.max_y - self.min_y )
            self.unit_for_x = self.unit_for_y
            
            # Getting one of the units so that we would have the same canvas unit for a unit of x and y in layout .
            #min_unit = min(self.unit_for_x, self.unit_for_y)
            #self.unit_for_x = min_unit
            #self.unit_for_y = min_unit

            # Getting radius for the node .
            self.init_node_radius = self.radius_to_unit*self.unit_for_x

            self.width = 2*self.margin + (self.max_x - self.min_x)*self.unit_for_x # This one is not used !
            #self.height = 2*self.margin + (self.max_y - self.min_y)*self.unit_for_y

            # self.canvas = tk.Canvas(self.canvas_frame, width=self.width, height=self.height, bg='white')
            self.canvas = tk.Canvas(self.canvas_frame, height=self.height, bg='white')
            self.canvas.pack(fill=tk.BOTH, expand=True)

            self.draw_graph()

            """ Drawing endpoints and junctions ."""

            # Getting nodes that are junction or endpoint .
            junctions = [ n for n in self.graph.nodes if self.graph.degree[n] > 2 ]
            print(junctions)
            endpoints =  [ n for n in self.graph.nodes if self.graph.degree[n] == 1 ]

            """
            
            1. Node widgets don't have junctions .
            
            """

            for node in self.node_widgets.keys():
                # Going over every node .

                if ( node not in junctions ) and ( node not in endpoints ) and ( node not in circular_drone_placement ):
                    # Checking if node is either a junction or an endpoint .
                    # If it is, then we don't enter if statement .
                    continue
                
                self.placed_drones.append(node) # Adding the node to placed drones .
                self.draw_create_node(node) # , color=Color.GREEN) # Redrawing the node to show that it is a placed drone .

        """ Creating frames and the side bar . """
        
        from side_window import SideBar

        # Creating an object that stores the side bar .
        self.side_bar = SideBar(self)      

        """ Creating an option where we either save to .obj drone placement or to .csv skeleton . """

        #blender_file=None, load_into=None,

        """"""

        self.canvas.bind("<ButtonPress-1>", self.on_press)
        self.canvas.bind("<B1-Motion>", self.on_drag)
        self.canvas.bind("<ButtonRelease-1>", self.on_release)
        self.canvas.bind("<MouseWheel>", self.zoom)

        # Available modes and id that tells us the current mode .
        self.modes = ["move", "delete_node", "delete_edge", "place_drone"]
        self.mode_funcs = [self.move, self.delete_node, self.delete_edge, self.place_drone]
        self.mode_id = 0

        # Create undo logic .
        # First let's create it for deletion.
        self.undo_list = []

        # Visulization mode.
        self.vizulaization_mode = "adjust_nodes"
        self.no_adjustment = False
        #self.placed_drones = {} # Here we store placed drones in "drone" mode .
        self.skeleton_node_pos = {}
        self.drone_num_length_to_drones = {}

        # We do this so that whenever a spacebar is pressed it would switch the mode even when the tkinter window has no focus .
        from pynput import keyboard
        def on_press(key):
            try:
                # Checking if char is 'c' or 'c' this way because if there is no char then it is going throw exceptino .
                if key.char == 'c' and False:
                    """
                    newgraph = self.widgets_to_graph()

                    self.graph = newgraph

                    self.node_widgets = {} # node -> canvas oval object
                    self.edge_widgets = {} # edge -> canvas line object
                    self.pos = {node: (node[0], node[1]) for node in self.graph.nodes()}
                    """

                    if self.vizulaization_mode == "adjust_nodes":
                        """
                        
                        We need to figure out this part .

                        1. so that we can go through vizualization modes . DONE!!!!!!!!!!

                        2. and remove nodes in the "drones" mode .
                            2.1. We want to store placed drones, and then get pack node adjustment mode . DONE!!!!!!!!!!
                            2.2. I need to check if node list gets updated if not we can create a new list .

                        3. We can adjust the algorithm by using diffusion model to generate skeleton and then use our algorithm to place drones on it .

                        """
                        newgraph = self.widgets_to_graph()

                        """
                        
                        Maybe here we create a graph that have nodes of different form compared to self.placed_drones ?
                        
                        """

                        self.graph = newgraph

                        #self.pos = {node: (node[0], node[1]) for node in self.graph.nodes()}
                        self.pos = {node: (self.pos[node][0], self.pos[node][1]) for node in self.graph.nodes()}

                        self.node_widgets = {} # node -> canvas oval object

                        #self.edge_widgets = {} # We need to save widgets because we don't interact with edges .

                        #self.pos = {node: (node[0], node[1]) for node in self.graph.nodes()}

                        """"""
                        self.vizulaization_mode = "drones" # For noe let's not stay in this mode .
                        self.no_adjustment = True # This one does the work !!!!!!!!!
                    else:
                        self.pos = self.skeleton_node_pos # Getting the skeleton positions .

                        self.node_widgets = {}
                        self.edge_widgets = {}

                        self.draw_graph()

                        for node in self.placed_drones:
                            #print(node)
                            self.draw_create_node(node, color=Color.GREEN) # Redrawing the node to show that it is a placed drone .

                        """
                        
                        Drawing from graph. Is self.graph the correct way ?
                        
                        """

                        self.vizulaization_mode = "adjust_nodes" # For noe let's not stay in this mode .
                        self.no_adjustment = False # This one does the work !!!!!!!!!

                        return

                        self.canvas.delete("all")

                        # Draw edges .
                        for u, v in self.graph.edges():
                            # Getting coordinates of the two points the define the edge .
                            x1, y1 = self.to_canvas_coords(*self.pos[u])
                            x2, y2 = self.to_canvas_coords(*self.pos[v])
                            
                            # Drawing a line .
                            line = self.canvas.create_line(x1, y1, x2, y2, fill='black')

                            # Saving the line object .
                            self.edge_widgets[(u, v)] = line


                        for p in points: #pivots:
                            node = tuple(p)
                            #print(node)
                            #self.placed_drones[node] = 
                            self.draw_create_node(node, delete=False)

                            """
                            
                            I need to save the nodes that are placed as drones .

                            self.node_widgets stores created nodes .

                            Then use this new dict to manipulate it and store it and save it .
                            
                            """

                            #self.node_widgets

                            # self.placed_drones[node] = self.node_widgets[node] # Storing node widgets of drones in a different dict .

                            # 1. I need to save nodes from the skeleton .
                            """"
                            28.08.2025 :
                            
                            1. Save nodes from the skeleton . Saved in self.skeleton_node_pos . DONE!!!!!!!!!!
                            2. Work only with placed drones . DONE!!!!!!!!!!
                            3. When switching mode save placed drones and switch to skeleton adjustment mode and vice verse.
                            
                            """

                        self.mode_id = 1 # Setting editor mode to 1 which is 'delete_node' .
                        self.undo_list = []


                    # 1. Create a function that initilizes all the variables with the new graph !!!!
                    # 2. Go through visualisation modes:
                    # 2.1. Mode where we adjust nodes.
                    # 2.2. Mode where we see drone placement .

                    #self.draw_graph()
                    #return
                    # We need to reset to whole editor .
                    # This function is going to initilize widgets .

                    # Splitting the skeleton into paths and [ endpoints, junctions ] .
                    print("finding points")
                    paths, pivots = self.find_points()
                    print(paths)
                    print(pivots)

                    # Maybe output all the paths together and all the endpoints and junctions together .
                    
                    #print(pivots)
                    #print(paths)

                    # We should pass paths and pivots of the form that already uses coordinates as elements and not ids .

                    from drone_place_algo import put_drones

                    pivot_coords = []
                    for pivot in pivots:
                        pivot_coords.append(self.pos[pivot])

                    _, points, drone_paths = put_drones(self, paths, pivot_coords, self.number_of_drones)

                    self.drone_paths = drone_paths

                    # print(paths)

                    #self.placed_drones = points[:] # Storing placed drones .
                    #self.placed_drones = {tuple(p): (p[0], p[1]) for p in points}

                    # I need to allow the user to amend placed drones .


                    #_, points = put_drones_min_dist(paths, pivots, 5.0)

                    # {"path": path, "start": junction, "end": current_node}

                    """ Drawing drones . """

                    self.canvas.delete("all")

                    # Draw edges .
                    for u, v in self.graph.edges():
                        # Getting coordinates of the two points the define the edge .
                        x1, y1 = self.to_canvas_coords(*self.pos[u])
                        x2, y2 = self.to_canvas_coords(*self.pos[v])
                        
                        # Drawing a line .
                        line = self.canvas.create_line(x1, y1, x2, y2, fill='black')

                        # Saving the line object .
                        self.edge_widgets[(u, v)] = line

                    # Storing the real skeleton's positions .
                    # We store it because later we change it to the drone positions .
                    # When we change to the drone positions we cannot anymore get self.pos used for drawing lines before .
                    self.skeleton_node_pos = self.pos

                    # Drawing drones .
                    self.pos = {tuple(p): (p[0], p[1]) for p in points} # Now self.pos stores drone positions .

                    """
                    
                    1. We want to redraw the skeleton that used self.pos before but now we have updated self.pos .
                    2. We should use self.skeleton_node_pos .

                    """

                    for p in points: #pivots:
                        node = tuple(p)
                        #print(node)
                        #self.placed_drones[node] = 
                        self.draw_create_node(node, delete=False)

                        """
                        
                        I need to save the nodes that are placed as drones .

                        self.node_widgets stores created nodes .

                        Then use this new dict to manipulate it and store it and save it .
                        
                        """

                        #self.node_widgets

                        # self.placed_drones[node] = self.node_widgets[node] # Storing node widgets of drones in a different dict .

                        # 1. I need to save nodes from the skeleton .
                        """"
                        28.08.2025 :
                        
                        1. Save nodes from the skeleton . Saved in self.skeleton_node_pos . DONE!!!!!!!!!!
                        2. Work only with placed drones . DONE!!!!!!!!!!
                        3. When switching mode save placed drones and switch to skeleton adjustment mode and vice verse.
                        
                        """

                    self.mode_id = 1 # Setting editor mode to 1 which is 'delete_node' .
                    self.undo_list = []

                    """"""
                    """"""
                    """"""
                    
                    # Swaping previous nodes back .
                    # self.pos = self.prev_nodes # Do smthing here because we loose skeleton if we don't take this instruction .

                    """
                    27.08.2026 plan :
                    
                    1. We need to allow adjusting the new nodes . DONE!!!!!!!!!!!
                    2. We need to set the mode to deleting node . DONE!!!!!!!!!!!
                    3. We should allow only this mode and redo action . <----
                        3.1. Change how edges are added to the widgets list because skeleton is static when we amend drone placements . NO CHANGE TO EDGES!!!!!!!!!
                        3.2. Edges are not drawn when in the 'drone' mode .
                    4. Maybe save undo list for different modes ?

                    4. We can save the new nodes when we switch back to skeleton mode . 
                    5. We need to change node widgets to drone mode . DONE!!!!! NO NEED TO CHANE!!!!!!!!!! Drones are saved in a completely different data structure!
                        5.1. Everything gets saved as we draw .
                    6. We need to allow storing which nodes have been removed in undo and we remove nodes from self.placed_drones .

                    """

                    # We have that self.pos saves drone positions but loses skeleton nodes . DONE!!!!
                    # Make sure when we pan, zoom works with drones. Make sure we cannot do node move, deletion and edge move .

                    # 1. Store letter's skeleton before showing drone placement . DONE!!!!!!!!!!
                    # 2. Somehow allow normal modification of proposed drone placement . DONE!!!!!!!!!!
                    # 3. Adjust based on the distance between drones. minimum distance between drones
                    #    because this is also given to the algorithm .
                    # 4. Add comments . DONE!!!!
                    # 5. Changing path length calculation .

                    

                    """
                    # Algorithms:

                    # Proposal 1 -
                    # 1. We could use RL or some iterative algorithm and start points at junctions and endpoints,
                    # and then put next nodes at the right distances inbetween and find the solution .
                    # put all the nodes that are the right distance away along the path.
                    # try them out. give the first working solution and then loop over all the possible solutions.
                    # that give the right solution and choose the one we are satisfied with .
                    # 2. pilnā pārlase bet mēs apstājamies pie pirmā derīgā rezultāta .
                    # 3. Use binary search to find the right point in the segment .
                    # 4. have a slider that allows to go over distances starting at min_distance .

                    # Proposal 1.1 :
                    # 1. Create a Maximum Independent Set (MIS) problem .
                    # 1.1. Integer Linear Programming (ILP)

                    # 2. Cost function .
                    # 2.1. Get a near-optimal solution,
                    # 2.2. and then do gradient descent,
                    # 2.3 Question: wouldn't it lead to finding a solution that might not have a min distance as in,
                        it finds a local optimum that has, for example, closer than min_dist nodes and some not,
                        and those that are not lead into optimum .
                        - the solution might be that there is lamda that is big and it makes the gradiant descent,
                        prefer the right distances.
                        TASK: maybe try another way that 100% gives the right distance?

                    # Proposal 2 : Maybe place nodes correctly at one path and then try with other paths .

                    # Proposal 3 : Maybe move path and then places nodes again .

                    Propasal 4 : move a node and then do LoopTools relaxation .

                    # Question: How do figure out the distance between drones because we only the lowest limit .

                    # We can find the middle point of text and rotate by 30 degrees .
                    """

                    """
                    
                    1. Create a slider for the height of letters . NEEDED!!!!!!
                    2. Put algorithm in another file . DONE!!!!!!!!!!

                    3. Create a new algorithm based on averages .
                    4. Define inputs for the editor. Maybe via .json if we have and .exe for this editor .

                    5. try smoothinG the skeleton .
                    6. try different letters .

                    7. Change how unit is chosen .
                    8. The algorithm must know which are pivots .
                    8.1. Just put pivots as in placed_drones to self.find_points()
                    
                    """
                
                elif key.char == 's' and False:
                    if self.save_file_name and os.path.isfile(self.save_file_name):
                        # Warn user that we are overwritting the existing file and ask if the user agrees .
                        print(f"Warning: '{self.save_file_name}' already exists.")

                        user_input = input("Do you want to overwrite it? (y/n): ")
                        if user_input.lower() != 'y':
                            print("Operation cancelled. File was not overwritten.")
                            return

                    # Saving the skeleton's paths in .json .

                    sk = {} # Creating a dictonry where we store skeleton data .
                    # We save nodes here .
                    nodes = {}
                    for k, v in self.pos.items():
                        # Creating an empty dict for the node .
                        nodes[str(k)] = {}

                        # Saving x and y coordinates for each node .
                        nodes[str(k)]["x"] = int(v[0])
                        nodes[str(k)]["y"] = int(v[1])
                    
                    sk["nodes"] = nodes

                    # Here we are saving edges .
                    edges = []
                    for u, v in self.edge_widgets.keys():
                        edges.append({"node1": str(u), "node2": str(v)})
                    
                    sk["edges"] = edges

                    # Save unit lengths .
                    sk["unit_for_x"] = self.unit_for_x
                    sk["unit_for_y"] = self.unit_for_y

                    """
                    self.min_x = min(xs)
                    self.max_x = max(xs)
                    self.min_y = min(ys)
                    self.max_y = max(ys)
                    """

                    # Getting the smallest coord in layout .
                    sk["min_x"] = float(self.min_x)
                    sk["min_y"] = float(self.min_y)

                    # Getting the width and height in canvas .
                    sk["width"] = float(self.width)
                    print(self.height)
                    sk["height"] = float(self.height)

                    # Opening non-existent file !!!!!!!!!!!
                    with open(self.save_file_name,'w') as f:#Opening file for storing dataset.
                        json.dump(sk, f)#Saving data in the file.

                    # When loading up we check if there is a .json !!!!!!!!!!!!!!!!!!!
                    print("Saved!!!!!")
                elif key.char == 'b' and False:
                    """ Holds the logic for saving drone placements into an .obj file . """

                    if self.blender_file is None and False:
                        # Entering here if blender file was not given and show an error .
                        print("Blender file name not given !")
                        return
                    
                    if self.vizulaization_mode != "drones" :
                        # Entering here if we are not in drones mode and show an error .
                        print("You are not in drone vizualiztion mode .")
                        return

                    if os.path.isfile(self.blender_file) and False:
                        # Warn user that we are overwritting the existing file and ask if the user agrees .
                        print(f"Warning: '{self.blender_file}' already exists.")

                        user_input = input("Do you want to overwrite it? (y/n): ")
                        if user_input.lower() != 'y':
                            print("Operation cancelled. File was not overwritten.")
                            return
                        
                    # Create .obj file .
                    #self.blender_file
                    try:
                        with open(self.blender_file, 'w') as f:
                            # Write a header comment.
                            f.write("# Generated by skeletO\n")

                            node_to_id = {}
                            i = 1

                            for drone_path in self.drone_paths :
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
                            max_y = 0
                            for (x, y), val in node_to_id.items():
                                #print(val)
                                min_y = min(min_y, y)
                                max_y = max(max_y, y)
                                f.write(f"v {x} {y} {0}\n")

                            print(f"min_y: {min_y}")
                            print(f"max_y: {max_y}")
                            print(f"diff: {max_y-min_y}")
                            print(f"height: {self.layout_height}")

                            """

                            new_x = x - min_x
                            new_y = y - min_y

                            flipped_x = height - new_x

                            """


                            for drone_path in self.drone_paths :
                                start = drone_path["start"]
                                end = drone_path["end"]
                                middle = drone_path["middle_nodes"]

                                current = start
                                for node in middle:
                                    f.write(f"l {node_to_id[current]} {node_to_id[(node[0], node[1])]}\n")
                                    current = (node[0], node[1])
                                
                                f.write(f"l {node_to_id[current]} {node_to_id[end]}\n")

                            print(".obj saved")

                            """
                            
                            1. y might need to be reversed .

                            2. Maybe we need to save in respect to which point each point is .
                                2.1. the path start point then if a point placed a face between the start node and current node and set curren node as start and repeat.
                                2.2. If no new node then add the last current node to the last path point.
                                2.3. Do this for each path .
                            2.4. Do this in drone placement part of drone for now without slider .

                            3. Save placed drone points .

                            4. Check the last gap in C and don't change the loaded file .s
                            
                            """
                            return

                            # Write all faces.
                            for edge in edges:
                                f.write("l")
                                for index in face:
                                    f.write(f" {index}")
                                f.write("\n")

                        print(f"Successfully created {self.blender_file} in the current directory.")
                        print(f"Path: {os.path.abspath(self.blender_file)}")
                    except IOError as e:
                        print(f"Error writing to file: {e}")
                        pass

                return
            except AttributeError:
                pass
            
            if key == keyboard.Key.enter:
                if self.modes[self.mode_id] == "delete_edge":

                    # Getting the edge's id's that we want to remove .
                    node1 = self.edge_delete_data["node1"]
                    node2 = self.edge_delete_data["node2"]

                    # Enter here both nodes are selected .
                    if ( node1 is not None ) and ( node2 is not None ):

                        # Resettomg self.edge_delete_data dict because we just performed deletion and we don't data stored .
                        self.edge_delete_data = {"node1": None, "node2": None}

                        """
                            Check which orientation of edge key is valid and then remove that edge .
                            What I mean is that we check which is the correct node order in the key for self.edge_widgets .
                            Once we figure out we delete the node from canvas and self.edge_widgets .
                        """
                        if (node1, node2) in self.edge_widgets:
                            self.canvas.delete(self.edge_widgets[node1, node2])
                            del self.edge_widgets[node1, node2]
                        else:
                            self.canvas.delete(self.edge_widgets[node2, node1])
                            del self.edge_widgets[node2, node1]

                        # Redrawing the two nodes of the edge that was deleted .
                        self.draw_two_or_one_nodes(node1, node2)

                        # Save the action in self.undo_list[] .
                        #undo = {"type": "delete_edge", "node1": node1, "node2": node2}
                        undo = UndoEdgeDel(self, node1, node2)
                        self.undo_list.append(undo)

            elif key == keyboard.Key.backspace and False:

                """
                
                * When deleting and then undoing and then panning green nodes disappear .

                """

                """

                0. Maybe create a function that takes two nodes and draws them with correct color . DONE!!!!!!!!!!

                0.1. Maybe draw nodes in a higher level mode with edges ?

                0.2. i should get that when we draw skeletons from graphs we need to have that self.layout_height is right .

                0.3. I need to remove a node from placed node list and when undoing the removal of the node we place the node back to the droen placement.

                0.4. Figure out the fact that Color is not defined in undoing.py . Maybe import there too ?

                !!!!!!!!!!!!

                0.5. When loading into blender i need to reverse the letters .

                0.6. Figure out with '0' . DONE!!!!!!!!!!

                0.7. Add char, file input via gui . DONE!!!!!!!!!

                ---------
                
                1. Make sure that forcefully placed drones when deselecting nodes have the right color .

                2. The same must happen when undone .

                3. placed drone list must be updated or remain the same .

                def draw_create_node(self, node, color='skyblue', delete=True):
                
                ###
                
                create a value for different colors that has the name of each type of node . DONE!!!!!!!!!

                We can allow the user select 1 or more paths and place drones per path and per letter . !!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!
                
                """

                if self.modes[self.mode_id] == "delete_edge":
                    # Enter here if we want remove node selection for deleting an edge .

                    # Getting node1 and node2 .
                    node1 = self.edge_delete_data["node1"]
                    node2 = self.edge_delete_data["node2"]

                    # Check if node1 and node2 are selected .
                    if node1 is not None or node2 is not None:
                        # Enter here only when a node is selected .

                        # Resetting self.edge_delete_data .
                        self.edge_delete_data = {"node1": None, "node2": None} 

                        # Redrawing the two nodes of the edge that was deleted .
                        self.draw_two_or_one_nodes(node1, node2)
                        
                        # If any node has been selected in this mode then we just want to deselect them and do nothing else .
                        return

                    # If there was no selection we perform undo .

                """
                Undoing actions . 
                Both move and delete actions .
                """

                return
                
                if not self.undo_list:
                    # Enter here if the self.undo_list is empty so that we wouldn't pop an empty list .
                    return
                
                # Getting undo dict .
                undo_el = self.undo_list.pop()

                if undo_el :
                    undo_el.undo()
                else :
                    print("There is nothing to undo !")

        # Creating a global keyboard listener and starting it .
        listener = keyboard.Listener(on_press=on_press)
        listener.start()
    
    def widgets_to_graph(self):
        """ This method transforms widgets into networkx graph . """

        G = nx.Graph()# Initilizng a graph. 

        # Going thorugh every final edge and adding it to the graph .
        for u, v in self.edge_widgets.keys():
            #self.pos[u]
            #G.add_edge(self.pos[u], self.pos[v])
            G.add_edge(u, v)

        return G

    """

    1. divide a path into evenly spaced parts . DONE!!!!
    2. find junctions and go from them in all the directions until we get an endpoint or another junction . Done!!!!

    3. remove an edge . DONE!!!!
    4. Create a graph from widgets . DONE!!!!

    5. try smoothinG the skeleton .

    """
    
    def find_points(self):
        """ A function that gives evenly spaced point. """

        def get_junctions(G):
            #  If there are 2 or more connections at the point it is a junction .
            return [n for n in G.nodes if G.degree[n] > 2 ]

        def get_end_points(G):
            return [n for n in G.nodes if G.degree[n] == 1 ]

        # Copying graph into a shorter naming .
        G = self.graph

        # Get junctions and endpoints .
        junctions = get_junctions(G)
        endpoints = get_end_points(G)

        """

        1. Here I need to add all the placed drones even those that are not junctions and endpoints .

        2. self.placed_drones already hold junctions and endpoints .

        """

        #self.placed_drones

        # Holds all the found paths .
        paths = []
        # Holds here the end of another path that has been already added .
        # We do it by storing the two end nodes. We can check if some path start with these nodes then that is the 
        # same path but reversed .
        added_paths = []

        # Go over all the junctions and paths that go out of these junctions .
        # If the path has already been checked then skip .
        pivot_points = junctions.copy()
        pivot_points.extend(endpoints.copy())

        #print(f"endpoints: {endpoints}")
        #print(f"junctions: {junctions}")
        #print(f"placed_drones: {self.placed_drones}")

        pivot_points = self.placed_drones.copy()

        #pivot_points = self.placed_drones.copy()

        for junction in pivot_points: # 1. Add endpoints to junctions!!!!!!!!!!!!!!!!!!!!!!!!!
            
            """ Choosing a start junction and going through neighbors . """
            current_node = junction # Initilizign current_node
            junction_neighbors = [n for n in G.neighbors(current_node)]

            print(junction_neighbors)
            
            for neighbor in junction_neighbors:
                
                # Checking if there is any path in the list and the path is in the list .
                if added_paths and ( (junction, neighbor) in added_paths ):
                    # We are checking if the path we are working has been added .
                    continue

                # Check if the path we are starting hasn't yet been added but just reversed .
                
                # Initilizing a path that at a junction and goes in the direction of a neighbor.
                path = []

                # I think we need to add junctions to the path so that the path knows where it started and ended .

                """ Choosing a neighbor as current . """
                # Setting previous as current node and changing current node to next node .
                prev_node = junction # current_node
                current_node = neighbor # next_node

                # Getting neighbors of current node .
                neighbors = [n for n in G.neighbors(current_node) if n != prev_node]

                print(f"len(neighbors) - {len(neighbors)}")

                while len(neighbors) == 1 :
                    # Adding current node because this node has only two neighbors as we need .
                    path.append(current_node)

                    # Getting the next set of prev and current nodes .
                    prev_node = current_node
                    # Set next node as current node .
                    current_node = neighbors[0]

                    # Getting neighbors of the current node excluding previous node .
                    neighbors = [n for n in G.neighbors(current_node) if n != prev_node]

                    if ( junction == current_node ) :
                        # If the shape is circular we enter here once we finish the loop .
                        break

                """
                
                We can check if the only neighbor is the starting point !
                
                """

                # Saving the path we have just found .
                added_paths.append((current_node, prev_node))

                # Creating a dictonary for the path we have found .
                path_dict = {"path": path, "start": junction, "end": current_node}
                # Append the path_dict to self.paths[] .
                paths.append(path_dict)

        return paths, pivot_points
    
    def switch_to_skeleton(self, change_pos):
        #self.pos = self.skeleton_node_pos # Getting the skeleton positions .

        if change_pos:
            self.pos = self.skeleton_node_pos

        self.node_widgets = {}
        self.edge_widgets = {}

        self.draw_graph()

        for node in self.placed_drones:
            #print(node)
            self.draw_create_node(node, color=Color.GREEN) # Redrawing the node to show that it is a placed drone .

        self.vizulaization_mode = "adjust_nodes" # For noe let's not stay in this mode .
        self.no_adjustment = False # This one does the work !!!!!!!!!

        self.drone_status.set(value="READY!")# Sets drone status to ready when leaving the drone mode .
        self.editor_mode.set(value="MODE: SKELETON")
    
    def switch_mode(self):

        if self.vizulaization_mode == "adjust_nodes":

            newgraph = self.widgets_to_graph()

            self.graph = newgraph

            #self.pos = {node: (node[0], node[1]) for node in self.graph.nodes()}
            self.pos = {node: (self.pos[node][0], self.pos[node][1]) for node in self.graph.nodes()}

            self.node_widgets = {} # node -> canvas oval object

            self.vizulaization_mode = "drones" # For noe let's not stay in this mode .
            self.no_adjustment = True # This one does the work !!!!!!!!!

            self.drone_status.set(value="READY!")# Sets drone status to ready before everything starts .
            self.editor_mode.set(value="MODE: DRONE")
        else:
            self.switch_to_skeleton(True)
            return
        
        exists = False
        if (self.number_of_drones, self.layout_height, self.min_dist) in self.drone_num_length_to_drones:
            exists  = True
            points = self.drone_num_length_to_drones[(self.number_of_drones, self.layout_height, self.min_dist)][0]
            drone_paths = self.drone_num_length_to_drones[(self.number_of_drones, self.layout_height, self.min_dist)][1]
            
            """
        
            * Check if for (self.number_of_drones, self.layout_height) there was skeleton change .

            We can check if skeleton is the same .

            1. Check if node in saved_pos is in self.pos | maybe not -> and vice verse .

            2. Check if coords of nodes are correct .

            """

            saved_pos = self.drone_num_length_to_drones[(self.number_of_drones, self.layout_height, self.min_dist)][2]

            for node, (x, y) in saved_pos.items():
                if node not in self.pos and self.pos[node] != (x, y):
                    exists = False
                    break

        if not exists :
            # Splitting the skeleton into paths and [ endpoints, junctions ] .
            paths, pivots = self.find_points()

            # We should pass paths and pivots of the form that already uses coordinates as elements and not ids .
            from drone_place_algo import put_drones

            pivot_coords = []
            for pivot in pivots:
                pivot_coords.append(self.pos[pivot])

            self.drone_status.set(value="PROCEEDING...")

            success, points, drone_paths = put_drones(self, paths, pivot_coords, self.number_of_drones)

            if not success:
                tk.messagebox.showinfo("Message", "Drone placement was unsuccessful!")
                self.drone_status.set(value="FAILED!!!")

                # If drone placement failed switch back to skeleton mode .
                self.switch_to_skeleton(False)
                return
            
            self.drone_status.set(value="SUCCESSFUL!!!")

            self.drone_num_length_to_drones[(self.number_of_drones, self.layout_height, self.min_dist)] = [points, drone_paths, self.pos]

        self.drone_paths = drone_paths


        """
        
        * When drone placement unsuccessful and we interact with canvas an error . line 569

        We return at 2157 before setting self.skeleton_node_pos ! 

        """
        

        """ Drawing drones . """

        self.canvas.delete("all")

        # Draw edges .
        for u, v in self.graph.edges():
            # Getting coordinates of the two points the define the edge .
            x1, y1 = self.to_canvas_coords(*self.pos[u])
            x2, y2 = self.to_canvas_coords(*self.pos[v])
            
            # Drawing a line .
            line = self.canvas.create_line(x1, y1, x2, y2, fill='black')

            # Saving the line object .
            self.edge_widgets[(u, v)] = line

        # Storing the real skeleton's positions .
        # We store it because later we change it to the drone positions .
        # When we change to the drone positions we cannot anymore get self.pos used for drawing lines before .
        self.skeleton_node_pos = self.pos

        # Drawing drones .
        self.pos = {tuple(p): (p[0], p[1]) for p in points} # Now self.pos stores drone positions .

        for p in points: #pivots:
            node = tuple(p)

            self.draw_create_node(node, delete=False)

            """
            
            I need to save the nodes that are placed as drones .

            self.node_widgets stores created nodes .

            Then use this new dict to manipulate it and store it and save it .
            
            """

            """"
            28.08.2025 :
            
            1. Save nodes from the skeleton . Saved in self.skeleton_node_pos . DONE!!!!!!!!!!
            2. Work only with placed drones . DONE!!!!!!!!!!
            3. When switching mode save placed drones and switch to skeleton adjustment mode and vice verse.

            * Save each node placement and in the control frame allow selecting saved variations !
            
            """

        self.mode_id = 1 # Setting editor mode to 1 which is 'delete_node' .
        self.undo_list = []

    def update_drones(self):

        """
        
        Check if we are doing the same as just before then do nothing just show message that no changes .
        
        """

        if self.vizulaization_mode != "drones":
            tk.messagebox.showinfo("Message", "You are not in drone placement mode!")
            return
        

        #prev_pos = self.pos
        self.pos = self.skeleton_node_pos
        
        exists = False
        if (self.number_of_drones, self.layout_height, self.min_dist) in self.drone_num_length_to_drones:
            print("Drone placement exists!")
            exists  = True
            points = self.drone_num_length_to_drones[(self.number_of_drones, self.layout_height, self.min_dist)][0]
            drone_paths = self.drone_num_length_to_drones[(self.number_of_drones, self.layout_height, self.min_dist)][1]

            saved_pos = self.drone_num_length_to_drones[(self.number_of_drones, self.layout_height, self.min_dist)][2]

            # We check if the settings are the same and the skeleton hasn't been changed .
            for node, (x, y) in saved_pos.items():
                if node not in self.pos and self.pos[node] != (x, y):
                    print("exists == False")
                    exists = False
                    break

        """

        exists is True.

        I think we are not using self.drone_paths . We don't need to because points stores everything .

        prev_pos holds previous drone placement that is why maybe it doesn't change .

        ---

        * Maybe if ask to update drones but nothing changed then after self.vizulaiztion check don't do anything .

        """
        
        success = False
        if not exists :
            # Splitting the skeleton into paths and [ endpoints, junctions ] .
            paths, pivots = self.find_points()

            # We should pass paths and pivots of the form that already uses coordinates as elements and not ids .
            from drone_place_algo import put_drones

            pivot_coords = []
            for pivot in pivots:
                pivot_coords.append(self.pos[pivot])

            self.drone_status.set(value="PROCEEDING...")

            success, points, drone_paths = put_drones(self, paths, pivot_coords, self.number_of_drones)

            if not success:
                tk.messagebox.showinfo("Message", "Drone placement was unsuccessful!")
                self.drone_status.set(value="FAILED!!!")
                #return
            else:
                self.drone_status.set(value="SUCCESSFUL!!!")

                self.drone_num_length_to_drones[(self.number_of_drones, self.layout_height, self.min_dist)] = [points, drone_paths, self.pos]

        self.drone_paths = drone_paths

        """ Drawing drones . """

        self.canvas.delete("all")

        # Draw edges .
        for u, v in self.graph.edges():
            # Getting coordinates of the two points the define the edge .
            x1, y1 = self.to_canvas_coords(*self.pos[u])
            x2, y2 = self.to_canvas_coords(*self.pos[v])
            
            # Drawing a line .
            line = self.canvas.create_line(x1, y1, x2, y2, fill='black')

            # Saving the line object .
            self.edge_widgets[(u, v)] = line

        # Storing the real skeleton's positions .
        # We store it because later we change it to the drone positions .
        # When we change to the drone positions we cannot anymore get self.pos used for drawing lines before .
        self.skeleton_node_pos = self.pos

        # Drawing drones .
        if success: # False
            self.pos = {tuple(p): (p[0], p[1]) for p in points} # Now self.pos stores drone positions .
        else:
            # Enters here !
            #points = prev_pos.copy() # points already hold the right values .
            #self.pos = prev_pos.copy()
            self.pos = {tuple(p): (p[0], p[1]) for p in points}
            print("here we are !")

            """
            
            * Check if we have that when we are in saved drone placement but we change drone count why it doesn't change drone placement,
            while being in drone placement mode but only after switching through modes.

            while in drone mode and we updated drone num and we go to saved drone placement no changes happen.

            """

        for p in points: #pivots:
            node = tuple(p)

            self.draw_create_node(node, delete=False)

        self.mode_id = 1 # Setting editor mode to 1 which is 'delete_node' .
        self.undo_list = []

        self.drone_status.set(value="READY!")

        """
        
        * Maybe we need to save self.number_of_drones, self.layout_height, self.min_dist of the last successful placement .

        * Maybe we need to show which mode we are in .

        """

def combine_graph(skel_graphs):
    G = nx.Graph()
    """
    rows, cols = np.nonzero(skel)

    for r, c in zip(rows, cols):
        for dr in [-1, 0, 1]:
            for dc in [-1, 0, 1]:
                if (dr == 0 and dc == 0):
                    continue
                rr, cc = r + dr, c + dc
                if 0 <= rr < skel.shape[0] and 0 <= cc < skel.shape[1] and skel[rr, cc]:
                    G.add_edge((r, c), (rr, cc))
    return G
    """
    #G1_reindexed = nx.convert_node_labels_to_integers(G1, first_label=0, ordering='default')
    # 'ordering="default"' preserves the relative order of nodes from G1.nodes()
    #print(f"\nG1 nodes (reindexed): {list(G1_reindexed.nodes())}")
    # Output might be [0, 1, 2, 3] depending on original node order

    # --- Step 2: Relabel G2's nodes starting *after* G1's new max ID ---
    # The next available ID is the number of nodes in G1_reindexed
    #start_id_for_G2 = G1_reindexed.number_of_nodes()
    #G2_reindexed = nx.convert_node_labels_to_integers(G2, first_label=start_id_for_G2, ordering='default')
    #print(f"G2 nodes (reindexed): {list(G2_reindexed.nodes())}")
    # Output might be [4, 5, 6] if G1_reindexed had 4 nodes

    # --- Step 3: Combine the two reindexed graphs ---
    # You can use nx.union to combine them
    #combined_graph = nx.union(G1_reindexed, G2_reindexed)

    #node_id = 0
    reindexed_graphs = []
    start_id = 0
    for graph in skel_graphs :
        reindexed_graph = nx.convert_node_labels_to_integers(graph, first_label=start_id, ordering='default')
        reindexed_graphs.append(reindexed_graph)

        start_id = reindexed_graph.numer_of_nodes()

        continue
        # Somehow we need nodes to change their id .
        for node in graph.nodes() :
            for neighbor in G.neighbors(node):
                G.add_edge(node, neighbor)

    combine_graph = nx.union_all(reindexed_graphs)

    return combine_graph

from pre_window import *

# === Example usage ===
if __name__ == "__main__":

    root = tk.Tk()

    choice = tk.StringVar(value="string")
    value = tk.StringVar(value="C")

    app = InitialSelector(root, choice, value)
    root.mainloop()

    """"""

    #result = {"choice": None, "value": None}

    #app = InitialSelector(root, result)

    

    #print(result)

    #print(choice.get())
    #print(value.get())

    #1. It should be able to create a simple workflow where I can get from text to blender without coding . "Coca Cola" "Happy Birthday" "590+" . John Doe .
    
    skeleton_graphs = []
    space_after_index = []
    if choice.get().lower() == "string" :
        sequence = value.get().strip()
        #sequence = "AVWMNZR" # 'j'
        #sequence = "make"
        #sequence = "C"
        #sequence = "CocaCola"
        #sequence = "o"

        #sequence = value.get()

        #sequence = "C"
        for i, letter in enumerate(sequence): # Here we have the sequence we want to place drones at .
            if letter == " ":
                index = i - 1 - len(space_after_index)
                space_after_index.append(index)
                continue

            print(letter)
            #Gettting an image of the letter.
            img = render_letter(letter, "arial.ttf")
            #img, base_line = render_letter_with_baseline(letter, "arial.ttf")

            #Getting skeleton from the image.
            skeleton = skeletonize_image(img)
            #Getting graph from skeleton.
            letter_skeleton_g = skeleton_to_graph(skeleton)

            # Adding a letter to the skelets .
            skeleton_graphs.append([letter, letter_skeleton_g])

        print("space indexes:")
        print(space_after_index)

    # Already here create the right graph .
    #combined_graph = combine_graph(skeleton_graphs)

    root = tk.Tk()
    root.title("Skeleton Graph Editor")

    # Here you can change how many drones you use for a letter .
    #editor = GraphEditor(root, skeleton_graphs, num_of_drones=50, load_from_file="many_letter_g.json", load_into="test.json")
    #editor = GraphEditor(root, skeleton_graphs, num_of_drones=300, load_from_file="coca_cola.json", load_into="coca_cola.json", blender_file="coca_cola.obj", height=800)
    #editor = GraphEditor(root, skeleton_graphs, num_of_drones=100, load_from_file="coca_cola_test.json", load_into="coca_cola_test.json", blender_file="coca_cola_v.4.0.obj", height=800)
    if choice.get().lower() == "file":
    #if False:
        editor = GraphEditor(root, [], [], num_of_drones=100, load_from_file=value.get(), load_into="coca_cola_test.json", blender_file="o.obj", height=800)
    else:
        editor = GraphEditor(root, skeleton_graphs, space_after_index, num_of_drones=100, load_into="coca_cola_test.json", blender_file="o.obj", height=800)
    # load_from_file="coca_cola_test.json", 
    root.mainloop()

    # Maybe we need that we check min_dist only within the letter??????????
    # 1. That could be an optimization .

    #while True :
    #    root.update_idletasks() # Processes idle tasks (e.g., redraws)
    #    root.update() 

"""

Possible inputs.

1. self.height and layout height,
2. num_of_drones,
3. load_into_file,
4. load_from_file,
5. skeleton_graphs and letters,
6. min_dist,
7. bounding box,

"""

""""

1. Check edge_delete_data . DONE!!!!!!!!!
2. Force height for the letter in term of pixel . DONE!!!!!!!!!!
    2.1. Set height as fixed number in pixels and calculate per unit based on this fixed number . DONE!!!!!!!!!!

3. Maybe we can check before reading from file if we have that file and get the height and use it for the editor . !!!!!!!!!!!!!!!!!!!!!!!!!!

4. Create a subprocess in blender to get dependencies ar os . or I can install pio in blender.

5. Find a different algorithm for skeletonization .

"""

"""
        
1. when moving green ones disappear . DONE!!!!!!
2. add placed drones when not loading up the file .
3. Remove a drone and check if less drones get the right placement in my algorithm .

"""

"""
                    
1. NEEDED!!!!!! Create a slider for the height of letters . Or a window where you input the height .
2. Put algorithm in another file . DONE!!!!!!!!!!

3. Create a new algorithm based on averages .
4. Define inputs for the editor. Maybe via .json if we have and .exe for this editor .
    4.1. Input could be blender mesh .

5. try smoothing the skeleton .
6. try different letters if they can be drawn that can be done through slider.

7. Change how unit is chosen .
8. The algorithm must know which are pivots .
    8.1. Just put pivots as in placed_drones to self.find_points()

9. Līdzināt agustumā .
10. create obj not css .

11. Put a function where we just define a point just like in a 'j' .

12. Difference between 'g' and 'a'. 'g' is below a different height . Or 'j' .

13. Height might change after deleting nodes so we need the editor to understand that you want the height to be adjusted and everything should be redrawn .

14. Slider can define height for all the letters .

15. combine 2 frames for selection and canvas .

"""

""" For a circle that is not drawn properly . """
# ry is smaller thatn rx.
# We want to check if multiplying by now the circle when translated to layout coords gives a unit circle .
# When we have these radiuses we get that the circle in layout coords is a unit circle.

# x_canvas_r^2 + ( y_canvas_r/b )^2 = 1
# x_canvas^2 + ( y_canvas/b )^2 = 1

# ( x_canvas/a )^2 + ( y_canvas/b )^2 = 1 -> Here we have canvas coordinates .
# ( x_canvas/x_r )^2 + ( y_canvas/y_r )^2 = 1 -> Here we divide by radius at x and y .
# x^2 + y^2 = 1
##################################################################
# x^2 + (y/b)^2 = 1 then we need y to be y*b so that we get a unit circle .
# x^2 + (y_new/y_r)^2 = 1 then we need y to be y_new=y*y_r so that we get a unit circle .
# What if we set b to 2 . NO!!!!

# When tkinter draws an elipse it is going to get that y_new=y_x_r to get all the ys and xs that satisfy this condition .
# So we know that the new elipse mathes to the unit circle as we need .

# To get a y in unit circle we need to divide y_new by x_r as in y_new/x_r .

# y_new is with respect to the middle of the elipse .

# rx and ry create this elipse .

# We need to check if the mapping from canvas circle to layout circle is correct as in it matches to a unit circle .
# Do we hava that y_new divides x_r ??????????

# We can check if we get y_new from layout-y .
# We can check how self.scale increases y and divides by x-unit and y-unit.
# We can try ignoring zoom at first .

# We can check if we multiply y by y_r which is the radius?

################################################################
# We can go from unit circle into an elipse!!!!!!!!!!!!!
# When we do these divisions we endup with a unit circle .
# Do we have that for points in between top, right, bottom and left we have unit circle too?
# When we divide these points do we get that they map to a unit circle too ?

# Functionality:

# 1. backspace does undo action if there is anything to undo .

# 2. Switching through modes - move and delete - via spacebar .
# 2.1. when delete you click at a node and it gets deleted. There is nothing more.
# 2.2. when we want to move the node we need to click at the node of interest and drag it without releasing the mouse or touchpad .
# 2.3. When we want to remove an edge we need to select two neighboring nodes.
# 2.4. When we can select nodes where we definitely want to place drones .

# 3. If we haven't clicked at a node we can do panning that is move the whole letter .

# 4. We can do zooming by scrolling .

# 5. Color change for a selected node .

# 6. We can save what has been changed via key - 'c' .

# 7. We can save via key - 's' .
# 7.1. There is a warning when we want to over-write an existing file .

# 8. We can see drone placement via key - 'c' . We can go from skeleton mode to drone placement mode via 'c' .

# 9. In drone placement mode we can remove drones that we don't want to be and do undo too .

# Potentially, for example, we can create mesh or skeleton in blender and if it is of the same structure we can import it and then place drones .
# Next I want to create an algorithm based on heuristic search . Heuristic could be how different each segment is from the average length in each path .

# For now that is it :)