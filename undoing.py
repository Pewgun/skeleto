from colors import Color

class UndoNodeDel:
    def __init__(self, editor, node, edges, saved_pos, is_placed):
        self.editor = editor
        self.node = node
        self.edges = edges
        self.saved_pos = saved_pos
        self.is_placed = is_placed
    
    def undo(self):
        """ A method for undoing node deletion action .

        Args:
            No inputs needed for this method .

        Returns:
            None: The method returns nothing it just undos the action by updating the editor .
        """

        # Adding the node to the self.pos dict .
        self.editor.pos[self.node] = self.saved_pos[0], self.saved_pos[1]

        # Redrawing the deleted node .
        if self.editor.vizulaization_mode == "drones" :
            # Entering here if we are in 'drones' vizualization_mode .

            # Passing [] for edges because we don't want edges to be drawn in 'drones' mode .
            self.editor.redraw_node(self.node, [], delete=False)
        else:
            """We have delete=False because the node and edges are not part of the canvas because they were deleted in the first place ."""
            if self.is_placed :
                # Enter here if delted node is 'green' .
                # If it is then when we undo this node we should have a 'green' node .
                self.editor.redraw_node(self.node, self.edges, color=Color.GREEN, delete=False)

                """ Add node to placed node list ."""

                self.editor.placed_drones.append(self.node)
            else :
                # Default node undo .
                self.editor.redraw_node(self.node, self.edges, delete=False)

class UndoMove:
    def __init__(self, editor, node, edges, coords):
        self.editor = editor
        self.node = node
        self.edges = edges
        self.coords = coords

    def undo(self):
        """ A method for undoing node movement action .

        Args:
            No inputs needed for this method .

        Returns:
            None: The method returns nothing it just undos the action by updating the editor .
        """

        # Updating self.pos dict .
        self.editor.pos[self.node] = self.coords
        
        # Redrawing the node from where it is now to where it was .
        self.editor.redraw_node(self.node, self.edges)

class UndoEdgeDel:
    def __init__(self, editor, node1, node2):
        self.editor = editor
        self.n1 = node1
        self.n2 = node2

    def undo(self):
        """ A method for undoing edge deletion action .

        Args:
            No inputs needed for this method .

        Returns:
            None: The method returns nothing it just undos the action by updating the editor .
        """

        # Draw an edge .
        # Getting coordinates of the updated edge .
        # We don't need to delete an edge because it is already removed .
        self.editor.draw_create_edge(self.n1, self.n2, delete=False)

        # Redrawing the two nodes of the edge that was deleted .
        self.editor.draw_two_or_one_nodes(self.n1, self.n2)