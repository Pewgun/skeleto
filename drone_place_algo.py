import numpy as np
import math

def euclidean_distance(p1, p2):
    """Calculates the Euclidean (straight-line) distance between two points."""
    return np.linalg.norm(np.array(p1) - np.array(p2))

def put_drones(self, paths, pivots, drone_n):
    """ A method for putting drones evenly spaced. """

    # Calculating the number of drones left after putting drones at the pivots .
    remaining_drones = drone_n - len(pivots)

    if remaining_drones < 0:
        # No remaining drones cannot be done .
        print("Not enough drones !!!!")
        return False, [], []
    elif remaining_drones == 0:
        return True, list(pivots), [] # drone_locs
    
    """ Here we need to do the check . """

    min_dist = self.min_dist
    
    #print(f"len(pivots): {len(pivots)}")
    #for i, pivot in enumerate(pivots):
    #    for i, pivot in enumerate(pivots):
    for i in range(len(pivots) - 1):#len(pivots)-1):
        #print("lol")
        # 0, 1, 2
        #print(f"i: {i}")
        for j in range(i+1, len(pivots)):
            # 1, 2
            #print(f"j: {j}")

            if euclidean_distance(pivots[i], pivots[j]) < min_dist :
                print()
                return False, [], []
    
    # Put drones at the pivots . !!!!!!!!!!!!!!!!!
    # HERE!!!!!!!!!!!!!!

    # Initilize the sum of the lengths of all the paths .
    all_path_len_sum = 0.0
    # Initilizing where we are going to store paths and lengths .
    path_and_data = []

    for path in paths:

        # Initilizing a previous and current point .
        prev_point = path["start"]
        #cur_point = path["path"][0]
        path_len_sum = 0.0
        # Create a path that has all the points up until the end point .
        adjusted_path = list(path["path"])
        adjusted_path.append(path["end"])

        # Going over the path and calculating the length of the path .
        for point in adjusted_path: #["path"]:
            # Calculating the length from previous point to current point .
            prev_x = self.pos[prev_point][0]
            prev_y = self.pos[prev_point][1]

            cur_x = self.pos[point][0]
            cur_y = self.pos[point][1]

            dist = ( ( prev_x - cur_x ) ** 2 + ( prev_y - cur_y ) ** 2 ) ** 0.5

            path_len_sum += dist

            prev_point = point
        
        all_path_len_sum += path_len_sum

        adjusted_path.insert(0, path["start"])

        path_and_data.append([adjusted_path, path_len_sum, 0])

    all_points = []

    path_and_data.sort(key=lambda x: x[1], reverse=True)
    # Calculate drones per path
    used_drones = 0
    for i, (path, length, _) in enumerate(path_and_data):

        ratio = length/all_path_len_sum

        desegnated_drones = 0

        if math.floor(remaining_drones*ratio) == 0.0:
            # Enters here if there are no drones desegnated.

            # We start from the longest path thus we can start allocating by at least one ,
            # by at least one because if we have drones left and further we have smaller paths.
            # Then we can at least put one drone starting from the biggest path .
            desegnated_drones = 1

        desegnated_drones += math.floor(remaining_drones*ratio)

        if used_drones + desegnated_drones > remaining_drones:
            # Entering here if we overshot max drone number .
            desegnated_drones = remaining_drones - used_drones

        # Updating the number of drones that have been used .
        used_drones += desegnated_drones

        # Storing the number of desegnated drones for each path .
        path_and_data[i][2] = desegnated_drones

        if used_drones == remaining_drones :
            # No drones left .
            break

    # Check if there are any drones left .

    if used_drones != remaining_drones:
        # In the previous step we could have mas not used 1 point per path.
        # Thus we won't get more points left then path.
        # Thus the next for loop is not going to have any leftover points .

        for i, (path, length, drone_count) in enumerate(path_and_data):
            path_and_data[i][2] = drone_count + 1
            used_drones += 1

            if used_drones == remaining_drones :
                # No drones left .
                break

    all_points.extend(pivots)

    #print("length: ",len(path_and_data))

    """

    1. For each path create a list of nodes starting from start, middle nodes and end node .

    """

    i = 0
    drone_paths = []
    # drone_paths[-1]["end"]
    for (path, length, drone_count) in path_and_data:
        print(f"i - {i}")
        i += 1
        nodes_in_order = {}
        nodes_in_order["start"] = self.pos[path[0]]
        nodes_in_order["end"] = self.pos[path[-1]]
        nodes_in_order["middle_nodes"] = []
        drone_paths.append(nodes_in_order)

        """
        i += 1
        if i != 3 and False:
            continue
        """

        #print(f"i - {i}")

        #i += 1
        # Going over all the paths and their lengths .

        # Type casting list of path nodes into numpy array for further manipulations .
        path_ar = np.array(list( [self.pos[point][0], self.pos[point][1]] for point in path ))
        # Getting distancese between each pair of nodes .
        dists = np.sqrt(np.sum(np.diff(path_ar, axis=0)**2, axis=1))
        # Summing up small segments into the length of the whole path.
        # We insert 0 at 0 for further manipulations as in
        # what if drone is in the first segment then we would skip it and start
        # after the first segment and not the beginning of the first segment .
        cumulative = np.insert(np.cumsum(dists), 0, 0)
        total_length = cumulative[-1]

        # Splitting the path into equally spaced segments.
        # We add 2 because when we splitting the path we have drones
        # inbetween 2 additionl points either junction or endpoint or both .
        distances = np.linspace(0, total_length, drone_count + 2)

        distance = max(distances[1], self.min_dist)# Getting the size of the part betwee 2 consecutive nodes .

        #print(distance)
        #distance = 20.0
        #min_dist = distance + 50.0

        #j = 0

        #all_points.append(path_ar[0])
        #all_points.append(path_ar[-1])

        """print("-----")"""
        #redoing = False
        max_i = 10 # Change the amount of max changes here.
        prev_last_gap_size = float("inf")
        prev_distance = 0.0
        prev_nodes = []
        mode = None

        binary_i = 0
        binary_mode = False

        mid = 0
        upper_bound = 0
        lower_bound = 0
        fraction = 0
        saved = []

        while True :
        #for i in range( max_i + 1 ):
            #dist_to_prev_node = 0.0
            n_drones_placed = 0
            j_last_drone = 0
            curNodes = []
            j = 0
            """
            print("----------------------------------------------")
            print(f"distance: {distance}")
            """

            last_point = path_ar[0] # NOT USED !!!!!!!!!!
            dist_to_prev_node = 0.0

            while j + 1 < len(cumulative):
                while j + 1 < len(cumulative) and (cumulative[j+1] - dist_to_prev_node) < distance:
                    j += 1

                # We know that we have to place node between j and j+1 .


                #t = ( ( distance + dist_to_prev_node ) - cumulative[j] ) / ( cumulative[j+1] - cumulative[j] + 1e-8 )

                #point = (1 - t) * path_ar[j] + t * path_ar[j+1]

                """
                
                1. calculate the exact point . DONE!!!!!!!!!!
                2. check the point if it works, If not then move ahead via tiny increments ( 0.01 or 0.001 ) else place the point. DONE!!!!!!!!!
                    2.1. Check if we need to change j if we extra moves by the distance that is over the next j + 1 .

                3. Save dist_to_prev_node and get back to the start .

                4. We need to chekc if the last node is correct ?
                
                """

                # This part check if the point that is going be placed has the rigth distances from the
                # other points as in at least min_dist .

                # j += 1 # Do I need this ?

                placed = False
                """
                print(f"len(cumulative) - {len(cumulative)}")
                print(f"path_ar - {len(path_ar)}")
                print(f"j - {j}")
                """

                extra = 0.0
                point = None
                while j + 1 < len(cumulative): # I changed j to j + 1 here and below .

                    # if ( cumulative[j+1] - dist_to_prev_node ) > distance : # We should know that this check is right after we placed a point .

                    #t = ( ( ( distance + extra ) + dist_to_prev_node ) - cumulative[j] ) / ( cumulative[j+1] - cumulative[j] ) #  + 1e-8 )
                    t = ( ( distance + extra + dist_to_prev_node ) - cumulative[j] ) / ( cumulative[j+1] - cumulative[j] )

                    #print(f"dist: {cumulative[j]}")

                    point = (1 - t) * path_ar[j] + t * path_ar[j + 1]

                    """
                    
                    We are inbetwenn j and j + 1 . 


                    
                    """

                    # Here we need to use point as path_ar[j] .
                    
                    """
                    if path_ar[j] == point :
                        # Enter here if point is the node we are currently at .
                        point = (1 - t) * path_ar[j] + t * path_ar[j+1]
                    else:
                        point = (1 - t) * point + t * path_ar[j+1]
                    """

                    """
                    
                    1. We can start from point .
                    2. We can start form path_ar[j] .

                    3. We first calculte distance from point to the next node . If the next segment within, then do point to path_ar[j+1] .

                    4. The point is in the middle or at j .
                    
                    """

                    #print("Check if can be placed !")
                    placed = True
                    cur_x, cur_y = point # path_ar[j]
                    for placed_p in all_points:
                        # This gives the distance between current node and placed node .
                        dist = euclidean_distance([cur_x, cur_y], placed_p)

                        """
                        print(f"curx - {cur_x}")
                        print(f"cur_y - {cur_y}")
                        print(f"pacedx - {placed_p[0]}")
                        print(f"pacedy - {placed_p[1]}")
                        print(dist)
                        """
                        if dist < min_dist:
                            # Enters here if 
                            #print("not placed 1")
                            placed = False
                            break
                    if placed:
                        # Check here too because curNodes haven't been placed yet but we want
                        # to check against them too .
                        for placed_p in curNodes:
                            dist = euclidean_distance([cur_x, cur_y], placed_p)
                            if dist < min_dist:
                                placed = False
                                #print("not placed 2")
                                break
                
                    if not placed:
                        # We don't eneter here because if enter then placed is definitely True .
                        # We need to go further in search .

                        size = cumulative[j+1] - cumulative[j]
                        dx = size / 1000
                        
                        if ( cumulative[j+1] - ( dist_to_prev_node + distance + ( extra + dx ) ) ) < 0 :
                            # We need to check if adding extra overshoots node at j+1 .
                            # We need to check if adding extra evershoots before actually adding it .
                            """"""
                            # Entering here if new extra overshoots node at j+1 .
                            # We behave as if we now start from the node j+1 .
                            j += 1
                            #print(j)
                            #print(len(cumulative))
                            #print(len(path_ar))

                            if j + 1 >= len(cumulative):
                                # We do + 1 because coordinates start from 0 so the last coordinate is len(cumulative) - 1.
                                break

                            #last_point = path_ar[j] # Saving the last point .

                            extra = cumulative[j+1] - dist_to_prev_node - distance 
                        else:
                            # Entering here if we haven't overshoot node at j+1 .

                            #size = cumulative[j+1] - cumulative[j]
                            extra += dx # size/1000 # Maybe divide the edge by 100 and then add each dx .

                        continue
                    else:
                        # We can place the point .
                        break
                
                if not placed:
                    # Enter here if we cannot place anything .
                    # Once we enter here then we when we get to the first while it is going to trigger instantly because distance is the same
                    # but it has failed .
                    #print("cannot place")
                    continue
                else:
                    dist = euclidean_distance(last_point, point)
                    #print(f"segment_dist: { cumulative[j] - dist_to_prev_node }")
                    #print(f"segment_dist: { distance + extra }")
                    #print(f"node - {path_ar[j]}")
                    #print(f"point - {point}")
                    #print()

                    """
                    
                    The distance increases but distance between nodes doesn't so we get in a position where the last gap size doesn't change .

                    Why do we have that distance is smaller than distance between nodes ?
                    Maybe check min_dist trigger function !

                    DONE!!!!!!!!!!
                    
                    """
                    
                    dist_to_prev_node = ( distance + extra ) + dist_to_prev_node #cumulative[j] +  # Changing j + 1 to j
                    curNodes.append(point) # path_ar[j])
                    last_point = point
                    #all_points.append(path_ar[j+1])
                    n_drones_placed += 1
                    # j_last_drone = j # I think this one is not used !!!!!!!!
                    #j += 1

                    if ( cumulative[j+1] - dist_to_prev_node ) > distance :
                        # Check if we should stay before j + 1 .
                        pass

                    # Maybe always work with point which is the last point we have put .
                    # If 

            #print(f"curnodes[{i}]: {curNodes}")
            #print(f"Nr.{i}: last gap along skeleton: {cumulative[j-1] - dist_to_prev_node}")
            #print(f"distance: {distance}")
            #print(f"n_drones_placed: {n_drones_placed} ")
            #print(f"mode - {mode}")

            #print()

            """
            
            The last node is not checked if we can put it or not. It actually fails for min_dist with other nodes . DONE!!!!

            The last gap size doesn't change .

            The gap is too big even though in the beginning it was smaller . That leads to smaller last gap .

            1. Use svg to creaet drone placement . Free svg files .

            2. Add point selection where want to put extra junction or endpoint . DONE!!!!!!!!!!

            3. Reverse engineering . Drift calculations . We have set path and the actual path .

            ------

            We can check if the amount of drones we can possibly place is below allocated number of drones .
            
            """

            #cur_last_gap_size = cumulative[j_last_drone] - dist_to_prev_node
            cur_last_gap_size = cumulative[j] - dist_to_prev_node

            

            """
            
            1. Let's calculate distance from the end node and and the last middle node . done!!!!!!!!!!

            2. When prev_last_gap_size < cur_last_gap_size do binary search. it basically says that the last node doesn't fit in . DONE!!!!!!!!!!
            2.1. Check drone count if some removed compared to what before and make sure we don't loose aything .

            3. Maybe use last gap as a indicator for binary search and not drone count ? DONE!!!!!!!!!
            4. Maybe we can cut the range in 100 pieces and find the smallest last gap ? DONE!!!!!!!!!
            Maybe the last on got deleted and extra got added ?

            5. Add this to increasing part DONE!!!!!!!!!!

            8. We can increase distance until the las gap start increasing and now we check the range between the current and previous distance. !!!!!!!!!

            8. curnodes remains the same even we restart search!!!!!!!!!!! NOT TRUE!!!!!!!!!!
            ----------------
            6. We can place drones and then adjust them based on heuristics .

            6.1. We check only the last gap. let's check all the gaps .

            7. We can create a button that creates .obj . Plus, there is prompt that asks for the file name and if already exists notifies the user.

            8. Save placed drones when going back in the skeleton mode so that wouldn't have to recalculate it again !!!!!!!!!!!!!!! maybe save it in a file??????????

            9. Can I simultaniously run manhy fraction checks at the same time? Does it increase the speed?

            """

            #print(curNodes[-1])
            
            if curNodes :
                dist = euclidean_distance(curNodes[-1], drone_paths[-1]['end'])


            print("---------")
            print(f"distance from the last two nodes: {dist} ")
            print(f"distance: {distance}")
            print(f"cur_last_gap_size: {cur_last_gap_size}")
            print("Drones placed: ", n_drones_placed)
            print()


            splits = 5 # The number that tells how big is the fraction compared to the interval that we traverse .

            if mode or binary_mode:
                # We enter here only if we have defined the mode .

                """"
                print("Entered")
                print(f"prev_last_gap_size: {prev_last_gap_size}")
                print(f"cur_last_gap_size: {cur_last_gap_size}")
                """
                if mode == "decreasing" or ( binary_mode and mode == "decreasing" ) :
                    if  prev_last_gap_size < cur_last_gap_size or (prev_last_gap_size == cur_last_gap_size ) or binary_mode: #and distance == prev_distance ) :

                        print("decreasing")
                        #print("i: ", binary_i)
                        print("Drones placed: ", n_drones_placed)

                        print(f"i: {binary_i + 1}, out of {splits}")

                        # Check 21 or 2 7/10 = i/30 = 21/30 

                        """
                        
                        (C/30)i = (c/10)*7
                        
                        """

                        """
                        
                        Maybe the first check figures out how many drones even fit in .

                        Maybe the problem comes from the fact that we want to put more drones than fit in. 
                        Or because the problem is not linear as in the distance is not the actual distance between drones along the path .
                        Maybe because the distances are consistent as in they are different for each gap .

                        1. We could placed drones and then calculate the average over distances between nodes via direct line and not over a path .
                        2. We can have an action that we reduce the amount of drones we want to place .
                        3. Figure out how much we allow drones to move ?

                        It is not efficient because an algorithm is ran every single time !
                        1. We can adjust the distance and check if two nodes already satisfy it .
                        2. Maybe use Dynamic Programming?
                        
                        3. We should be calculating average over the direct distance between nodes !

                        This traverse with each path !!!!!!!!! O(n)

                        Maybe call this algorithm 'Skeleto' without the last 'n' . !!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!

                        ###############3

                        1. Set min to 7 .
                        2. Add to gui the possibility to change min_dist .
                        3. Automatically add a point to a zero . A designer can then remova and place drone wherever he or she wants .
                        4. export pogas un failu nosaukumi .
                        5. save in a way when a fail system appears .
                        6. Paralelism and concurrency .
                        7. GPU CUDA and pytorch .
                        8. Maybe we can allow point to move of the skeleton . Threshold .
                        
                        9. when redoing edge delete we get that green color disappears .
                        10. Delete edge doesn't remove an edge. When an edge gets removed and then we change the height we get that the edgers weren't removed .

                        [1, 2, 3, 4, 5, 6, 7]
                        [1, 2, 3, 4, 5, 1, 2]

                        start = 0
                        end = 6

                        I have many paths compared to 'C' that might cause the problem .

                        I can create a chatbot .

                        curNodes is empty because no nodes were placed .

                        """

                        if not binary_mode :
                            upper_bound = distance # This one is bigger that prev_distance . But the last gap increased which shouldn't happen
                            lower_bound = prev_distance # This wasn't enough for the last gap to be of the same size .
                            fraction = (upper_bound - lower_bound ) / splits
                            binary_mode = True

                        saved.append([curNodes, abs(distance-cur_last_gap_size)])

                        distance = lower_bound + fraction*binary_i
                        binary_i += 1

                        if binary_i >= splits and False:
                            user_input = input("Do you want to continue? (y/n): ")
                            if user_input.lower() != 'y':
                                print("The traverse end!")
                                break

                        if binary_i == splits:
                            # Calculate the best distance .
                            min_val = float('inf')
                            nodes = None
                            for saved_nodes in saved :
                                if min_val > saved_nodes[1]:
                                    nodes = saved_nodes[0]
                                    min_val = saved_nodes[1]

                            curNodes = nodes
                            break

                        continue

                        #prev_last_gap_size = cur_last_gap_size
                        #prev_nodes = curNodes

                        # In decreasing distance increases .

                        """
                        
                        We know that the last gap increased .

                        so if it decreases it is good 
                        
                        """

                        if not binary_mode :
                            upper_bound = distance # This one too big .
                            lower_bound = prev_distance # This one too small .

                            mid = (upper_bound - lower_bound)/2 # Middle point between distances .
                            distance = lower_bound + mid
                        else:
                            #if prev_drones_placed == n_drones_placed:
                            #if cur_last_gap_size < prev_last_gap_size :
                            if abs(cur_last_gap_size - distance) < 1e-4 :
                                break
                            elif cur_last_gap_size > distance :
                                # If we can place as many drones as we want .
                                # It is good !

                                # cur_last_gap_size decreased that means that distance is not too big and we can lift the lower bound .
                                lower_bound = distance
                            else: # cur_last_gap_size > prev_last_gap_size :
                                upper_bound = distance

                            print(f"upper_bound: {upper_bound}")
                            print(f"lower_bound: {lower_bound}")

                            mid = (upper_bound - lower_bound)/2 # Middle point between distances .
                            distance = lower_bound + mid

                        #prev_last_gap_size = cur_last_gap_size
                        binary_mode = True

                        """"""

                        # Place drones and check if we can place enough drones ?

                        """"""


                        # We do this because once the last gap size becomes bigger that 
                        # means distance between nodes before is way too big which means the last node
                        # doesn't fit in thus the last gap size increases because the node gets removed .
                        # Thus when the last node doesn't fit in that means the space gets added to the last gap .
                        #curNodes = prev_nodes
                        binary_i += 1
                        if binary_i == 10 :
                            break
                        else:
                            continue
                    #elif prev_last_gap_size == cur_last_gap_size and distance == prev_distance:
                    #    curNodes = prev_nodes
                    #    break
                elif mode == "increasing" or ( binary_mode and mode == "increasing" ):
                    if prev_last_gap_size > cur_last_gap_size or ( prev_last_gap_size == cur_last_gap_size ) or binary_mode: # and distance == prev_distance ) :
                        print("increasing")
                        # 1. The distance decreases even though prev_last_gap_size == cur_last_gap_size 1!!!!!
                        # Try without = symbol . Maybe as we decrease the distance we just cannot fit other drones closer
                        # so the last gap size doesn't move . DONE!!!!
                        """

                        1. Maybe we need only distance == prev_distance check ?
                        2. Check why prev_last_gap_size == cur_last_gap_size on its own doesn't work ?

                        PROBLEM: The problem is that we are "increasing" mode and cur_last_gap_size overshoots distance thus it doesn't perform the right action .

                        We can add that we can toggle min_dist and height manually.

                        1. I need to solve the issue with overshoothing,
                        2. Add an action that I can do post-prossesing on the placed drones where I can remove drones that I don't need,
                        3. Maybe add the action that we can remove the last node in the path this way clearing up the way.

                        SOLUTION:

                        I think we don't even need prev_last_gap_size == cur_last_gap_size check because later all the routes are checked .

                        """

                        # 2. As we decrease distance I want to know that we haven't ovrshot min_dist .

                        # 3. We check if there is the same distance in a row and the same last gap .

                        # 4. Later we have that we don't check when self.distance becomes smaller than the last gap .
                        # 5. Once the gap out-grows the distance!!!!!!!!!!!!!!!!!
                        #splits = 10

                        if not binary_mode :
                            upper_bound = distance # This one too big .
                            lower_bound = prev_distance # This one too small .
                            fraction = (upper_bound - lower_bound ) / splits
                            binary_mode = True

                        saved.append([curNodes, abs(distance-cur_last_gap_size)])

                        distance = lower_bound + fraction*binary_i
                        binary_i += 1

                        if binary_i == splits + 1:
                            # Calculate the best distance .
                            min_val = float('inf')
                            nodes = None
                            for saved_nodes in saved :
                                if min_val > saved_nodes[1]:
                                    nodes = saved_nodes[0]
                                    min_val = saved_nodes[1]

                            curNodes = nodes
                            break

                        continue
                        curNodes = prev_nodes
                        break
                    #elif prev_last_gap_size == cur_last_gap_size and distance == prev_distance:
                    #    curNodes = prev_nodes
                    #    break

            prev_last_gap_size = cur_last_gap_size
            prev_distance = distance
            prev_drones_placed = n_drones_placed

            prev_nodes = curNodes
            
            #if redoing:
            #    break
                
            """
            1.  We need to put nodes but not in the final lsit. DONE!!!!!!!!!
            2.  We sometimes start with the distance that is smaller than the smallest,
                maybe initilize the distance differently. Maybe it dosn't matter becuase DONE!!!!
                if the the length of the path is not divisible by min_dist, then why even worry.
            2.1. Solution: We could increase dist higher than the min-dist to counteract bigger gap at the end.
            """

            if n_drones_placed > 0 :
                cur_last_gap_size = cumulative[ j ] - dist_to_prev_node # j should be the last drone in the path .

                """
                If new distance is the number we add to each edge to make the last gap equal to the
                other gaps .

                1. Maybe we need to do more than 2 times because new distance might be bigger but still
                to small to do any chang because the valid distances between nodes are bigger
                even than the new distance . DONE!!!!
                """

                # 1. Check if the last gap is too small. Maybe remove the last node or decrease the size of 
                # The node .
                # 2. Maybe we don't need the check if cur_last_gap_size because the the formula might be the
                # same.
                #    Answer: I think we need another if because there are actions that are not in the current if .
                # DONE!!!!

                # 3. We could create a mode where we can add the base line . DONE!!!!

                # 4. Instead of for loop let's use while loop. What if predtermined number of tries
                # isn't enough ????

                #if min_dist < distance and cur_last_gap_size > distance:
                if abs( cur_last_gap_size - distance ) < 1e-6:
                    # Checking if the difference is smaller than some threshold .
                    # There is nothing to do !!!!
                    break
                elif cur_last_gap_size > distance and ( not mode or mode == "decreasing" ):
                    mode = "decreasing"
                    print("cur_last_gap_size > distance")
                    #last_gap_size = cumulative[ j - 1 ] - dist_to_prev_node
                    new_distance = distance + ( cur_last_gap_size - distance ) / ( n_drones_placed + 1 )
                    
                    """ Explanation for distance adjustment . """
                    # 1. The last gap always shrinks because we add a smaller portion 
                    # which is ( cur_last_gap_size - distance every _ single iteration to 
                    # previous distance ,
                    # 2. n_drones_palced + 1 will be at least 2 which means that we 
                    # take a smaller portion of the difference every single time ,
                    # 3. the last gap becomes smaller because we talk some part of it
                    # and spread across previous edges .


                    distance = new_distance
                    # prev_last_gap_size = cur_last_gap_size
                    continue
                elif cur_last_gap_size < distance and mode == "decreasing" :
                    # Maybe stop or we just do binary search for some iterations between the last distance and current distance .
                    # The last distance was smaller than the last gap size !
                    # Start with the middle nnd then do binary search .

                    # 1. Maybe for the beginning do without the binary search !

                    """

                    We are increasing "distance". The last gap is biiger than the "distance".

                    We overshot the last gap !

                    """
                    break

                    #pass
                elif cur_last_gap_size < distance and ( not mode or mode == "increasing" ):

                #elif cur_last_gap_size > distance and mode == "increasing" :

                
                    """

                    1. What if we are in 'increasing' and we get cur_last_gap_size gets bigger than or equal to distance ?

                    2. Maybe we need to change 'increasing' to 'decreasing' . We are increasing the last gap that's why it is called so .

                    if cur_last_gap_size > distance and mode == "increasing" :
                    
                    I wondered when mod == None we need to check for something extra. NO, because everything is already taken into consideration.

                    """

                    """print("cur_last_gap_size < distance")"""
                    # It jumps between increasing and decreasing!!!!!!!!!!!!!!!!!!!!!!!

                    """ Entering here if the last gap is bigger than the distance . """
                    mode = "increasing"
                    # 1. Adjust the distance by decreasing it.
                    # 2. We want to decrease as long as it doesn't get small again.
                    #   because if it does then we have that a new node has been added.
                    #   That's when we stop
                    # 3. We need to compute overhead for gaps before and then spread them
                    # over the last gap.
                    """
                    (distance - cur_last_gap_size) * n_drones_placed / ( n_drones_placed + 1 )

                    last_gap += value

                    new_distance = cur_last_gap_size + (distance - cur_last_gap_size) * n_drones_placed / ( n_drones_placed + 1 )

                    """
                    
                    new_distance = distance - ( distance - cur_last_gap_size ) / ( n_drones_placed + 1 )

                    distance = new_distance
                    continue
                elif cur_last_gap_size > distance and mode == "increasing" :
                    # Maybe stop or we just do binary search for some iterations between the last distance and current distance .
                    # The last distance was smaller than the last gap size !

                    # Start with the middle and do binary search .

                    # 1. Maybe for the beginning do without the binary search !
                    break

                    #pass

                # Perfectly we don't even get here !!!!!!!!!!

                distances = np.linspace(0, total_length, n_drones_placed + 2)
                """print(f"n_drones_placed: {n_drones_placed} ")"""
                #distance = distances[1]-0.1# Getting the size of the part betwee 2 consecutive nodes
                distance = distances[1]*0.7
                """print(f"distance: {distance}")"""
                # redoing = True
                
                #print(f"last point to the end: {euclidean_distance(path_ar[j-1], path_ar[j_last_drone])}")
                continue
            else:
                break

        all_points.extend(curNodes)

        #nodes_in_order["middle_nodes"] = []
        drone_paths[-1]["middle_nodes"] = curNodes

        """
        
        1. After here we place as many as we can or we can gradually reduce the number of drones we want to place and try and stop once we can place at least some of them .
        
        """

        continue

        #break

        #print(f"distance: {distance}")
        """print(f"min-dist: {min_dist}")"""
        #print()
        
        j = 0
        """ This part places at least one point in the path . """

        # 1. Maybe we should add as many as we can or some limit ?
        # 1.1. Gets in here if placed zero drones and we want at least 1 without the distance condition .
        if n_drones_placed == 0:
            j += 1
            placed = False
            while j < len(cumulative):
                placed = True
                cur_x, cur_y = path_ar[j]
                for placed_p in all_points:
                    dist = euclidean_distance([cur_x, cur_y], placed_p)
                    if dist < min_dist:
                        placed = False
                        break
            
                if not placed:
                    # We need to go further in search .
                    j += 1
                    continue
                else:
                    # We can place the point .
                    break
            
            if placed:
                dist_to_prev_node = cumulative[j+1]
                all_points.append(path_ar[j+1])
    
        # If none placed then retry without evenly spaced distance .
        continue

        # Update distances to include that we choose a point that is farther along the path .
        # Maybe calculate the distance in between and go that distance and if it is not enough
        # go more thus we don't need to have distances numpy array !!!!!!!!!

        # We calculate where the drone is in the segment where it is .
        #t = (d - cumulative[j]) / (cumulative[j+1] - cumulative[j] + 1e-8)
        #point = (1 - t) * path_ar[j] + t * path_ar[j+1]
        # Adding the point for drone to the list .
        #all_points.append(tuple(point))

        j = 0
        # We are calculating at wich little segment we get that we need to put a drone .
        for d in distances[1:-1]:
            # We add up untill we reach a point where the cummulative distance reaches drones location .
            while cumulative[j+1] < d:
                j += 1
            
            # This part check if the point that is going be placed has the rigth distances from the
            # other points as in at least min_dist .
            """
            placed = True
            for placed_p in all_points:
                dist = euclidean_distance([cur_x, cur_y], placed_p)
                if dist < min_dist:
                    placed = False
                    break
            
            if not placed:
                j += 1
                continue
            """

            # Update distances to include that we choose a point that is farther along the path .
            # Maybe calculate the distance in between and go that distance and if it is not enough
            # go more thus we don't need to have distances numpy array !!!!!!!!!

            # We calculate where the drone is in the segment where it is .
            t = (d - cumulative[j]) / (cumulative[j+1] - cumulative[j] + 1e-8)
            point = (1 - t) * path_ar[j] + t * path_ar[j+1]
            # Adding the point for drone to the list .
            all_points.append(tuple(point))
            
    # Add junctions and endpoints .
    # all_points.extend(pivots)

    #print(drone_paths)
    return True, all_points, drone_paths # drone_locs    