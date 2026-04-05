import sys
from collections import deque, namedtuple

# Define constants for clarity
HORIZONTAL = 0
VERTICAL = 1

# Using a namedtuple for a readable state representation
PositionState = namedtuple("PositionState", ["row", "col", "orientation", "steps"])

# --- Helper Functions ---

def is_in_bounds(row, col, total_rows, total_cols):
    """Checks if a given coordinate is within the grid boundaries."""
    return 0 <= row < total_rows and 0 <= col < total_cols

def is_valid_move(layout, row, col, ladder_length, orientation, total_rows, total_cols):
    """Checks if the ladder, centered at (row, col), is in a valid position."""
    if not is_in_bounds(row, col, total_rows, total_cols):
        return False
    
    half_len = ladder_length // 2
    
    if orientation == HORIZONTAL:
        for offset in range(-half_len, half_len + 1):
            check_col = col + offset
            if not is_in_bounds(row, check_col, total_rows, total_cols) or \
               layout[row][check_col] == 'B':
                return False
    else:  # VERTICAL
        for offset in range(-half_len, half_len + 1):
            check_row = row + offset
            if not is_in_bounds(check_row, col, total_rows, total_cols) or \
               layout[check_row][col] == 'B':
                return False
    return True

def is_valid_rotation(layout, row, col, ladder_length, total_rows, total_cols):
    """Checks if the 3x3 (or NxN) area around the center is clear for rotation."""
    half_len = ladder_length // 2
    for r_offset in range(-half_len, half_len + 1):
        for c_offset in range(-half_len, half_len + 1):
            check_row = row + r_offset
            check_col = col + c_offset
            if not is_in_bounds(check_row, check_col, total_rows, total_cols) or \
               layout[check_row][check_col] == 'B':
                return False
    return True

# --- Main Solver Function ---

def solve_ladder_path(layout):
    """
    Finds the minimum number of moves to get the ladder from 'l' to 'L'
    using Breadth-First Search (BFS).
    """
    if not layout:
        return -1
    
    total_rows = len(layout)
    total_cols = len(layout[0])
    
    start_coords = []
    target_coords = []
    
    # Find positions of the start ('l') and target ('L') ladders
    for r_idx in range(total_rows):
        for c_idx in range(total_cols):
            if layout[r_idx][c_idx] == 'l':
                start_coords.append((r_idx, c_idx))
            elif layout[r_idx][c_idx] == 'L':
                target_coords.append((r_idx, c_idx))

    # If no start or target, impossible
    if not start_coords or not target_coords:
        return -1
        
    ladder_length = len(start_coords)
    half_len = ladder_length // 2

    # Find start center and orientation
    if start_coords[0][0] == start_coords[1][0]:  # Same row -> Horizontal
        start_orientation = HORIZONTAL
    else:
        start_orientation = VERTICAL
    start_row = start_coords[half_len][0]
    start_col = start_coords[half_len][1]
        
    # Find target center and orientation
    if target_coords[0][0] == target_coords[1][0]:  # Same row -> Horizontal
        target_orientation = HORIZONTAL
    else:
        target_orientation = VERTICAL
    target_row = target_coords[half_len][0]
    target_col = target_coords[half_len][1]
    
    # Deltas for 4-directional movement (Up, Down, Left, Right)
    row_deltas = [-1, 1, 0, 0]
    col_deltas = [0, 0, -1, 1]

    # --- BFS Implementation ---
    # Use a deque for an efficient queue
    bfs_queue = deque()
    # Use a set to store visited (row, col, orientation) tuples
    visited_states = set()

    # Add the starting state
    start_state = PositionState(start_row, start_col, start_orientation, 0)
    bfs_queue.append(start_state)
    visited_states.add((start_row, start_col, start_orientation))
    
    while bfs_queue:
        current_state = bfs_queue.popleft()
        
        # Goal check
        if (current_state.row == target_row and
            current_state.col == target_col and
            current_state.orientation == target_orientation):
            return current_state.steps

        # 1. Try moving in all 4 directions
        for i in range(4):
            next_row = current_state.row + row_deltas[i]
            next_col = current_state.col + col_deltas[i]
            
            # This tuple represents the state we want to visit
            next_state_tuple = (next_row, next_col, current_state.orientation)
            
            if next_state_tuple not in visited_states and \
               is_valid_move(layout, next_row, next_col, ladder_length, current_state.orientation, total_rows, total_cols):
                
                visited_states.add(next_state_tuple)
                new_state = PositionState(next_row, next_col, current_state.orientation, current_state.steps + 1)
                bfs_queue.append(new_state)

        # 2. Try rotating
        next_orientation = 1 - current_state.orientation  # Flip 0 to 1, or 1 to 0
        rotation_state_tuple = (current_state.row, current_state.col, next_orientation)

        if rotation_state_tuple not in visited_states and \
           is_valid_rotation(layout, current_state.row, current_state.col, ladder_length, total_rows, total_cols):
           
            visited_states.add(rotation_state_tuple)
            rotated_state = PositionState(current_state.row, current_state.col, next_orientation, current_state.steps + 1)
            bfs_queue.append(rotated_state)
    
    return -1  # Impossible to reach the target

# --- Main execution block to read input and print output ---
if __name__ == "__main__":
    try:
        # Read grid dimensions
        m_rows, n_cols = map(int, sys.stdin.readline().split())
        
        # Read the grid layout
        grid_layout = []
        for _ in range(m_rows):
            grid_layout.append(sys.stdin.readline().strip())
        
        # Solve the problem
        final_distance = solve_ladder_path(grid_layout)
        
        # Print the result
        if final_distance == -1:
            print("Impossible")
        else:
            print(final_distance)
            
    except EOFError:
        pass
    except Exception as e:
        # Handle potential runtime errors
        print(f"An error occurred: {e}", file=sys.stderr)