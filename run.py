def move_drone(self, drone):
        # 1. If finished, do nothing
        if drone.is_finished:
            return None

        # 2. Check if the drone is currently waiting (cost > 1)
        if drone.wait_timer > 0:
            drone.wait_timer -= 1
            return None  # Still waiting, no move this turn

        # 3. Get the next zone using an index, NOT pop()
        current_idx = drone.path_index
        
        # Check if there is a next zone
        if current_idx + 1 < len(drone.path.nodes):
            next_zone = drone.path.nodes[current_idx + 1]
            
            # MOVE THE DRONE
            drone.current_location = next_zone.name
            drone.path_index += 1
            
            # Look up the cost of the new zone and set the drone's wait timer
            # (If cost is 2, wait_timer becomes 1, so it waits next turn)
            zone_cost = next_zone.metadata.cost
            if zone_cost > 1:
                drone.wait_timer = zone_cost - 1
                
            # Check if it reached the very last node
            if drone.path_index == len(drone.path.nodes) - 1:
                drone.is_finished = True
                
            # Return the formatted string for printing
            return f"D{drone.id}-{drone.current_location}"
            
        return None

    def run(self):
        finished_drones = set()
        step = 0

        while len(finished_drones) < len(self.drones):
            step += 1
            moves_this_step = [] # Collect all moves for this step
            
            for drone in self.drones:
                if not drone.is_finished:
                    
                    # Try to move the drone
                    move_string = self.move_drone(drone)
                    
                    # If it successfully moved, add it to the print list
                    if move_string:
                        moves_this_step.append(move_string)

                    # If it just finished, add to finished set
                    if drone.is_finished:
                        finished_drones.add(drone)

            # Print the step and all moves on one line
            if moves_this_step:
                print(f"--- Step {step} ---")
                print(" ".join(moves_this_step))