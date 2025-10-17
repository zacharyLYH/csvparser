import csv
import os
import curses
from typing import Optional, Tuple

def validate_data_not_empty(data: list[list[str]]) -> Optional[str]:
    """
    Validate that data is not empty.
    
    Args:
        data: 2D array containing CSV data
        
    Returns:
        Error message if invalid, None if valid
    """
    if not data or len(data) == 0:
        return "Data is empty or invalid"
    return None

def find_column_index(header_name: str, header: list[str]) -> int:
    """
    Find the column index for a given header name.
    
    Args:
        header_name: Name of the column to find
        header: List of header names
        
    Returns:
        Column index if found, -1 if not found
    """
    column_index = -1
    for i in range(len(header)):
        if header[i] == header_name:
            column_index = i
            break
    return column_index

def build_header_error_message(header_name: str, header: list[str]) -> str:
    """
    Build an error message listing available headers.
    
    Args:
        header_name: The header name that was not found
        header: List of available header names
        
    Returns:
        Formatted error message
    """
    available_headers = ""
    for i in range(len(header)):
        if i > 0:
            available_headers += ", "
        available_headers += header[i]
    return f"Header '{header_name}' not found. Available headers: [{available_headers}]"

def number_comparison(header_name: str, value: str, operator: str, data: list[list[str]]) -> Tuple[Optional[list[list[str]]], Optional[str]]:
    """
    Filter CSV data by column value using numerical comparison
    
    Args:
        header_name (str): Name of the column to filter by
        value (str): Numerical value to compare against
        operator (str): Operator to use in the comparison (gte, gt, lte, lt, eq, ne)
        data (list): 2D array containing CSV data with header in first row
        
    Returns:
        tuple: (result, error_message) where:
            - result: 2D array with matching rows, or None if error
            - error_message: None if successful, or error description string
    """
    # Validate operator
    if operator not in ["gte", "gt", "lte", "lt", "eq", "ne"]:
        return None, "Invalid operator. Supported operators: gte, gt, lte, lt, eq, ne"
    
    # Check if data is empty
    error = validate_data_not_empty(data)
    if error:
        return None, error
    
    header = data[0]
    
    # Find the column index for the header_name
    column_index = find_column_index(header_name, header)
    
    # Check if header was found
    if column_index == -1:
        return None, build_header_error_message(header_name, header)
    
    # Try to convert the comparison value to a number
    try:
        compare_value = float(value)
    except ValueError:
        return None, f"Value '{value}' is not a valid number"
    
    # Filter rows based on operator
    result = []
    for i in range(1, len(data)):
        row = data[i]
        try:
            row_value = float(row[column_index])
            match = False
            
            if operator == "eq" and row_value == compare_value:
                match = True
            elif operator == "ne" and row_value != compare_value:
                match = True
            elif operator == "gt" and row_value > compare_value:
                match = True
            elif operator == "gte" and row_value >= compare_value:
                match = True
            elif operator == "lt" and row_value < compare_value:
                match = True
            elif operator == "lte" and row_value <= compare_value:
                match = True
            
            if match:
                result.append(row)
        except ValueError:
            # Skip rows with non-numeric values in the column
            continue
    
    # Return result with no error
    return result, None

def string_comparison(header_name: str, value: str, operator: str, data: list[list[str]]) -> Tuple[Optional[list[list[str]]], Optional[str]]:
    """
    Filter CSV data by column value
    
    Args:
        header_name (str): Name of the column to filter by
        value (str): Value to match in that column
        operator (str): Operator to use in the comparison (eq, ne)
        data (list): 2D array containing CSV data with header in first row
        
    Returns:
        tuple: (result, error_message) where:
            - result: 2D array with matching rows, or None if error
            - error_message: None if successful, or error description string
    """
    # Validate operator
    if operator not in ["eq", "ne"]:
        return None, "Invalid operator. Supported operators: eq, ne"
    
    # Check if data is empty
    error = validate_data_not_empty(data)
    if error:
        return None, error
    
    header = data[0]
    
    # Find the column index for the header_name
    column_index = find_column_index(header_name, header)
    
    # Check if header was found
    if column_index == -1:
        return None, build_header_error_message(header_name, header)
    
    # Filter rows based on operator
    result = []
    for i in range(1, len(data)):
        row = data[i]
        if operator == "eq" and row[column_index] == value:
            result.append(row)
        elif operator == "ne" and row[column_index] != value:
            result.append(row)
    
    # Return result with no error
    return result, None

def get_smallest_or_largest_number_from_header(header_name: str, mode: str, data: list[list[str]]) -> Tuple[Optional[list[str]], Optional[str]]:
    """
    Get the row with the smallest or largest number from a column in the data using bubble sort.
    
    Args:
        header_name (str): Name of the column to search
        mode (str): Either "smallest" or "largest"
        data (list): 2D array containing CSV data with header in first row
        
    Returns:
        tuple: (result, error_message) where:
            - result: Row with the smallest or largest number, or None if error
            - error_message: None if successful, or error description string
    """
    # Validate mode
    if mode not in ["smallest", "largest"]:
        return None, "Invalid mode. Supported modes: smallest, largest"
    
    # Check if data is empty
    error = validate_data_not_empty(data)
    if error:
        return None, error
    
    header = data[0]
    
    # Find the column index for the header_name
    column_index = find_column_index(header_name, header)
    
    # Check if header was found
    if column_index == -1:
        return None, build_header_error_message(header_name, header)
    
    # Check if we have any data rows
    if len(data) <= 1:
        return None, f"No data rows found in column '{header_name}'"
    
    # Naive check: verify first row has numeric data in the column
    first_row = data[1]
    if len(first_row) <= column_index:
        return None, f"Column '{header_name}' is empty in first data row"
    
    try:
        float(first_row[column_index])
    except ValueError:
        return None, f"Column '{header_name}' does not contain numeric data"
    
    # Extract numeric values and their row indices
    values = []
    indices = []
    for i in range(1, len(data)):
        row = data[i]
        num = float(row[column_index])
        values.append(num)
        indices.append(i)
    
    # Use bubble sort to sort indices by their corresponding values
    n = len(values)
    for i in range(n):
        for j in range(0, n - i - 1):
            if values[j] > values[j + 1]:
                # Swap values
                temp_val = values[j]
                values[j] = values[j + 1]
                values[j + 1] = temp_val
                # Swap corresponding indices
                temp_idx = indices[j]
                indices[j] = indices[j + 1]
                indices[j + 1] = temp_idx
    
    # Return the row at the appropriate index based on mode
    if mode == "smallest":
        return data[indices[0]], None
    else:  # mode == "largest"
        return data[indices[n - 1]], None

def get_numeric_statistics_from_header(header_name: str, mode: str, data: list[list[str]]) -> Tuple[Optional[float], Optional[str]]:
    """
    Calculate numeric statistics (sum or avg) from a column in the data.
    
    Args:
        header_name (str): Name of the column to calculate statistics for
        mode (str): Either "sum" or "avg"
        data (list): 2D array containing CSV data with header in first row
        
    Returns:
        tuple: (result, error_message) where:
            - result: Calculated statistic (float), or None if error
            - error_message: None if successful, or error description string
    """
    # Validate mode
    if mode not in ["sum", "avg"]:
        return None, "Invalid mode. Supported modes: sum, avg"
    
    # Check if data is empty
    error = validate_data_not_empty(data)
    if error:
        return None, error
    
    header = data[0]
    
    # Find the column index for the header_name
    column_index = find_column_index(header_name, header)
    
    # Check if header was found
    if column_index == -1:
        return None, build_header_error_message(header_name, header)
    
    # Check if we have any data rows
    if len(data) <= 1:
        return None, f"No data rows found in column '{header_name}'"
    
    # Naive check: verify first row has numeric data in the column
    first_row = data[1]
    if len(first_row) <= column_index:
        return None, f"Column '{header_name}' is empty in first data row"
    
    try:
        float(first_row[column_index])
    except ValueError:
        return None, f"Column '{header_name}' does not contain numeric data"
    
    # Calculate sum
    total = 0.0
    count = 0
    for i in range(1, len(data)):
        row = data[i]
        num = float(row[column_index])
        total = total + num
        count = count + 1
    
    # Return result based on mode
    if mode == "sum":
        return total, None
    else:  # mode == "avg"
        avg = total / count
        return avg, None

def parse_csv(filename: str) -> list[list[str]]:
    """
    Parse a CSV file from the current directory and return it as a 2D array.
    
    Args:
        filename (str): Name of the CSV file to parse
        
    Returns:
        list: 2D array (list of lists) containing CSV data, or empty list if file not found
    """
    current_dir = os.path.dirname(os.path.abspath(__file__))
    file_path = os.path.join(current_dir, filename)
    if not os.path.exists(file_path):
        return []
    
    if not filename.lower().endswith('.csv'):
        return []
    
    try:
        result = []
        with open(file_path, 'r', newline='', encoding='utf-8') as csvfile:
            csv_reader = csv.reader(csvfile)
            for row in csv_reader:
                result.append(row)
        return result
    except Exception as e:
        print(f"Error reading CSV file: {e}")
        return []

def draw_menu(stdscr, current_row, menu_items, title="CSV Tools Menu"):
    """Draw menu with highlighted selection"""
    stdscr.clear()
    h, w = stdscr.getmaxyx()
    
    # Draw title
    title_x = (w - len(title)) // 2
    stdscr.addstr(1, title_x, title, curses.A_BOLD)
    stdscr.addstr(2, title_x - 2, "=" * (len(title) + 4), curses.A_DIM)
    
    # Draw menu items
    start_y = 4
    for idx, item in enumerate(menu_items):
        x = w // 2 - len(item) // 2
        y = start_y + idx
        
        if idx == current_row:
            stdscr.attron(curses.color_pair(1))
            stdscr.addstr(y, x, item)
            stdscr.attroff(curses.color_pair(1))
        else:
            stdscr.addstr(y, x, item)
    
    # Draw instructions at bottom
    instructions = "Use ↑/↓ arrows to navigate, Enter to select, Q to quit"
    stdscr.addstr(h - 2, (w - len(instructions)) // 2, instructions, curses.A_DIM)
    
    stdscr.refresh()

def get_input(stdscr, prompt, y_offset=0, show_options=None, options_label="Available options"):
    """Get user input in TUI mode"""
    h, w = stdscr.getmaxyx()
    y = h // 2 + y_offset
    x = 5
    
    stdscr.clear()
    
    # Show options if provided (like available headers)
    if show_options:
        options_str = ", ".join(show_options)
        stdscr.addstr(2, x, f"{options_label}:", curses.A_DIM)
        
        # Handle long option lists by wrapping
        if len(options_str) <= w - x - 5:
            stdscr.addstr(3, x, options_str, curses.A_DIM)
        else:
            # Split into multiple lines
            line_y = 3
            current_line = []
            for opt in show_options:
                test_line = ", ".join(current_line + [opt])
                if len(test_line) <= w - x - 5:
                    current_line.append(opt)
                else:
                    if current_line:
                        stdscr.addstr(line_y, x, ", ".join(current_line), curses.A_DIM)
                        line_y += 1
                    current_line = [opt]
            if current_line and line_y < h - 5:
                stdscr.addstr(line_y, x, ", ".join(current_line), curses.A_DIM)
    
    stdscr.addstr(y, x, prompt, curses.A_BOLD)
    stdscr.addstr(y + 1, x, "> ")
    stdscr.refresh()
    
    curses.echo()
    curses.curs_set(1)
    
    input_str = stdscr.getstr(y + 1, x + 2, 50).decode('utf-8')
    
    curses.noecho()
    curses.curs_set(0)
    
    return input_str.strip()

def show_message(stdscr, message, title="Result", wait=True):
    """Display a message in TUI"""
    stdscr.clear()
    h, w = stdscr.getmaxyx()
    
    # Draw title
    title_x = (w - len(title)) // 2
    stdscr.addstr(2, title_x, title, curses.A_BOLD | curses.A_UNDERLINE)
    
    # Draw message (handle multi-line)
    lines = message.split('\n')
    start_y = 4
    for i, line in enumerate(lines):
        if start_y + i < h - 3:
            stdscr.addstr(start_y + i, 5, line[:w-10])
    
    if wait:
        # Draw "Press any key" at bottom
        prompt = "Press any key to continue..."
        stdscr.addstr(h - 2, (w - len(prompt)) // 2, prompt, curses.A_DIM)
        stdscr.refresh()
        stdscr.getch()

def display_rows(stdscr, rows, header_name="", mode=""):
    """Display filtered rows or results"""
    if not rows:
        show_message(stdscr, "No matching rows found.")
        return
    
    message = f"Found {len(rows)} matching row(s):\n\n"
    for i, row in enumerate(rows):
        if i < 50:  # Limit display
            message += f"Row {i + 1}: {row}\n"
    
    if len(rows) > 50:
        message += f"\n... and {len(rows) - 50} more rows"
    
    show_message(stdscr, message, f"Results - {len(rows)} rows")

def run_string_comparison(stdscr, data):
    """Handle string comparison tool"""
    stdscr.clear()
    stdscr.addstr(2, 5, "String Comparison Tool", curses.A_BOLD)
    stdscr.addstr(3, 5, "Operators: eq (equals), ne (not equals)", curses.A_DIM)
    stdscr.refresh()
    
    operator = get_input(stdscr, "Enter operator:", 0, show_options=["eq", "ne"], options_label="Available operators")
    if not operator:
        return
    
    headers = data[0] if data else []
    header_name = get_input(stdscr, "Enter column name:", 0, show_options=headers, options_label="Available columns")
    if not header_name:
        return
    
    value = get_input(stdscr, "Enter value to compare:", 0)
    if not value:
        return
    
    result, error = string_comparison(header_name, value, operator, data)
    
    if error:
        show_message(stdscr, f"Error: {error}", "Error")
    else:
        display_rows(stdscr, result)

def run_numeric_comparison(stdscr, data):
    """Handle numeric comparison tool"""
    stdscr.clear()
    stdscr.addstr(2, 5, "Numeric Comparison Tool", curses.A_BOLD)
    stdscr.addstr(3, 5, "Operators: eq, ne, gt (>), gte (>=), lt (<), lte (<=)", curses.A_DIM)
    stdscr.refresh()
    
    operator = get_input(stdscr, "Enter operator:", 0, show_options=["eq", "ne", "gt", "gte", "lt", "lte"], options_label="Available operators")
    if not operator:
        return
    
    headers = data[0] if data else []
    header_name = get_input(stdscr, "Enter column name:", 0, show_options=headers, options_label="Available columns")
    if not header_name:
        return
    
    value = get_input(stdscr, "Enter numeric value:", 0)
    if not value:
        return
    
    result, error = number_comparison(header_name, value, operator, data)
    
    if error:
        show_message(stdscr, f"Error: {error}", "Error")
    else:
        display_rows(stdscr, result)

def run_smallest_largest(stdscr, data):
    """Handle smallest/largest tool"""
    stdscr.clear()
    stdscr.addstr(2, 5, "Get Row with Smallest/Largest Number", curses.A_BOLD)
    stdscr.addstr(3, 5, "Modes: smallest, largest", curses.A_DIM)
    stdscr.refresh()
    
    mode = get_input(stdscr, "Enter mode:", 0, show_options=["smallest", "largest"], options_label="Available modes")
    if not mode:
        return
    
    headers = data[0] if data else []
    header_name = get_input(stdscr, "Enter column name:", 0, show_options=headers, options_label="Available columns")
    if not header_name:
        return
    
    result, error = get_smallest_or_largest_number_from_header(header_name, mode, data)
    
    if error:
        show_message(stdscr, f"Error: {error}", "Error")
    elif result:
        show_message(stdscr, f"Result row:\n{result}", f"{mode.upper()} Row")
    else:
        show_message(stdscr, "No result found.", "Result")

def run_statistics(stdscr, data):
    """Handle statistics tool"""
    stdscr.clear()
    stdscr.addstr(2, 5, "Calculate Statistics", curses.A_BOLD)
    stdscr.addstr(3, 5, "Modes: sum, avg", curses.A_DIM)
    stdscr.refresh()
    
    mode = get_input(stdscr, "Enter mode:", 0, show_options=["sum", "avg"], options_label="Available modes")
    if not mode:
        return
    
    headers = data[0] if data else []
    header_name = get_input(stdscr, "Enter column name:", 0, show_options=headers, options_label="Available columns")
    if not header_name:
        return
    
    result, error = get_numeric_statistics_from_header(header_name, mode, data)
    
    if error:
        show_message(stdscr, f"Error: {error}", "Error")
    elif result is not None:
        show_message(stdscr, f"{mode.upper()} of '{header_name}': {result}", "Statistics Result")
    else:
        show_message(stdscr, "No result found.", "Result")

def main_tui(stdscr):
    """Main TUI application"""
    # Initialize colors
    curses.curs_set(0)
    curses.init_pair(1, curses.COLOR_BLACK, curses.COLOR_CYAN)
    curses.init_pair(2, curses.COLOR_GREEN, curses.COLOR_BLACK)
    
    # Get CSV file
    file_name = get_input(stdscr, "Enter the name of the CSV file:", -2)
    data = parse_csv(file_name)
    
    if not data:
        show_message(stdscr, "Error: Could not read CSV file", "Error")
        return
    
    # Show CSV info
    info = f"CSV Loaded Successfully!\n\n"
    info += f"Header: {', '.join(data[0])}\n"
    info += f"Total rows: {len(data)}\n"
    info += f"Data rows: {len(data) - 1}"
    show_message(stdscr, info, "CSV Info")
    
    # Menu items
    menu_items = [
        "1. String Comparison (eq, ne)",
        "2. Numeric Comparison (eq, ne, gt, gte, lt, lte)",
        "3. Get row with smallest/largest number",
        "4. Calculate statistics (sum, avg)",
    ]
    
    current_row = 0
    
    while True:
        draw_menu(stdscr, current_row, menu_items)
        
        key = stdscr.getch()
        
        if key == curses.KEY_UP and current_row > 0:
            current_row -= 1
        elif key == curses.KEY_DOWN and current_row < len(menu_items) - 1:
            current_row += 1
        elif key == ord('\n'): 
            if current_row == 0:
                run_string_comparison(stdscr, data)
            elif current_row == 1:
                run_numeric_comparison(stdscr, data)
            elif current_row == 2:
                run_smallest_largest(stdscr, data)
            elif current_row == 3:
                run_statistics(stdscr, data)
        elif key == ord('q') or key == ord('Q'):
            break

if __name__ == "__main__":
    try:
        curses.wrapper(main_tui)
    except KeyboardInterrupt:
        print("\nGoodbye!")
        