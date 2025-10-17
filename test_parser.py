import unittest
from parser import parse_csv, string_comparison, number_comparison, get_smallest_or_largest_number_from_header, get_numeric_statistics_from_header

class TestParseCSV(unittest.TestCase):
    """Test cases for the parse_csv function"""
    
    def test_parse_existing_csv(self):
        """Test parsing an existing CSV file"""
        result = parse_csv("employees.csv")
        self.assertIsInstance(result, list)
        self.assertGreater(len(result), 0)
        self.assertEqual(result[0], ['Name', 'Age', 'City', 'Occupation'])
    
    def test_parse_nonexistent_file(self):
        """Test parsing a file that doesn't exist"""
        result = parse_csv("nonexistent.csv")
        self.assertEqual(result, [])
    
    def test_parse_non_csv_file(self):
        """Test parsing a file without .csv extension"""
        result = parse_csv("test_file.txt")
        self.assertEqual(result, [])
    
    def test_parse_csv_returns_2d_array(self):
        """Test that parse_csv returns a proper 2D array"""
        result = parse_csv("employees.csv")
        self.assertIsInstance(result, list)
        if result:
            for row in result:
                self.assertIsInstance(row, list)
    
    def test_parse_csv_correct_row_count(self):
        """Test that parse_csv returns correct number of rows"""
        result = parse_csv("employees.csv")
        # employees.csv has 7 rows (1 header + 6 data rows)
        self.assertEqual(len(result), 7)


class TestStringComparisonEquals(unittest.TestCase):
    """Test cases for the string_comparison function with 'eq' operator"""
    
    def setUp(self):
        """Set up test data before each test"""
        self.sample_data = [
            ['Name', 'Age', 'City', 'Occupation'],
            ['John Doe', '28', 'New York', 'Software Engineer'],
            ['Jane Smith', '34', 'San Francisco', 'Product Manager'],
            ['Mike Johnson', '45', 'Chicago', 'Data Scientist'],
            ['Emily Davis', '29', 'Boston', 'UX Designer'],
            ['Robert Brown', '52', 'Seattle', 'Engineering Manager'],
            ['Sarah Wilson', '31', 'Austin', 'Backend Developer']
        ]
    
    def test_filter_by_occupation_software_engineer(self):
        """Test filtering by Occupation = 'Software Engineer'"""
        result, error = string_comparison("Occupation", "Software Engineer", "eq", self.sample_data)
        self.assertIsNone(error)
        self.assertIsNotNone(result)
        self.assertEqual(len(result), 1)  # 1 match (no header)
        self.assertEqual(result[0][0], 'John Doe')
    
    def test_filter_by_city(self):
        """Test filtering by City = 'Boston'"""
        result, error = string_comparison("City", "Boston", "eq", self.sample_data)
        self.assertIsNone(error)
        self.assertIsNotNone(result)
        self.assertEqual(len(result), 1)  # 1 match (no header)
        self.assertEqual(result[0][0], 'Emily Davis')
    
    def test_filter_no_matches(self):
        """Test filtering with a value that has no matches"""
        result, error = string_comparison("City", "Los Angeles", "eq", self.sample_data)
        self.assertIsNone(error)
        self.assertIsNotNone(result)
        self.assertEqual(len(result), 0)  # No matches, no data rows
    
    def test_invalid_header_name(self):
        """Test filtering with an invalid header name"""
        result, error = string_comparison("InvalidColumn", "test", "eq", self.sample_data)
        self.assertIsNone(result)
        self.assertIsNotNone(error)
        self.assertIn("Header 'InvalidColumn' not found", error)
        self.assertIn("Available headers", error)
    
    def test_empty_data(self):
        """Test filtering with empty data"""
        result, error = string_comparison("Name", "test", "eq", [])
        self.assertIsNone(result)
        self.assertIsNotNone(error)
        self.assertEqual(error, "Data is empty or invalid")
    
    def test_none_data(self):
        """Test filtering with None data"""
        result, error = string_comparison("Name", "test", "eq", None)
        self.assertIsNone(result)
        self.assertIsNotNone(error)
        self.assertEqual(error, "Data is empty or invalid")
    
    def test_multiple_matches(self):
        """Test filtering that returns multiple matches"""
        # Add another Software Engineer to test data
        test_data = self.sample_data.copy()
        test_data.append(['Alice Brown', '30', 'Portland', 'Software Engineer'])
        
        result, error = string_comparison("Occupation", "Software Engineer", "eq", test_data)
        self.assertIsNone(error)
        self.assertIsNotNone(result)
        self.assertEqual(len(result), 2)  # 2 matches (no header)
    
    def test_filter_returns_data_only(self):
        """Test that filtering returns only data rows (no header)"""
        result, error = string_comparison("Age", "28", "eq", self.sample_data)
        self.assertIsNone(error)
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0], ['John Doe', '28', 'New York', 'Software Engineer'])
    
    def test_case_sensitive_matching(self):
        """Test that value matching is case-sensitive"""
        result, error = string_comparison("City", "boston", "eq", self.sample_data)  # lowercase
        self.assertIsNone(error)
        self.assertEqual(len(result), 0)  # No matches (Boston vs boston)
    
    def test_invalid_operator(self):
        """Test that invalid operator returns error"""
        result, error = string_comparison("City", "Boston", "invalid", self.sample_data)
        self.assertIsNone(result)
        self.assertIsNotNone(error)
        self.assertIn("Invalid operator", error)


class TestStringComparisonNotEquals(unittest.TestCase):
    """Test cases for the string_comparison function with 'ne' operator"""
    
    def setUp(self):
        """Set up test data before each test"""
        self.sample_data = [
            ['Name', 'Age', 'City', 'Occupation'],
            ['John Doe', '28', 'New York', 'Software Engineer'],
            ['Jane Smith', '34', 'San Francisco', 'Product Manager'],
            ['Mike Johnson', '45', 'Chicago', 'Data Scientist'],
            ['Emily Davis', '29', 'Boston', 'UX Designer'],
            ['Robert Brown', '52', 'Seattle', 'Engineering Manager'],
            ['Sarah Wilson', '31', 'Austin', 'Backend Developer']
        ]
    
    def test_filter_exclude_software_engineer(self):
        """Test filtering by Occupation != 'Software Engineer'"""
        result, error = string_comparison("Occupation", "Software Engineer", "ne", self.sample_data)
        self.assertIsNone(error)
        self.assertIsNotNone(result)
        self.assertEqual(len(result), 5)  # 5 non-matching rows (no header)
        # Verify John Doe (Software Engineer) is NOT in results
        for row in result:
            self.assertNotEqual(row[0], 'John Doe')
    
    def test_filter_exclude_by_city(self):
        """Test filtering by City != 'Boston'"""
        result, error = string_comparison("City", "Boston", "ne", self.sample_data)
        self.assertIsNone(error)
        self.assertIsNotNone(result)
        self.assertEqual(len(result), 5)  # 5 non-matching rows (no header)
        # Verify Emily Davis (Boston) is NOT in results
        for row in result:
            self.assertNotEqual(row[0], 'Emily Davis')
    
    def test_filter_all_rows_match(self):
        """Test filtering where all rows don't match (all rows returned)"""
        result, error = string_comparison("City", "Los Angeles", "ne", self.sample_data)
        self.assertIsNone(error)
        self.assertIsNotNone(result)
        self.assertEqual(len(result), 6)  # All 6 data rows (no header)
    
    def test_filter_no_rows_match(self):
        """Test filtering where all rows match the exclusion (no rows returned)"""
        # Create data where all have same occupation
        test_data = [
            ['Name', 'Occupation'],
            ['John Doe', 'Engineer'],
            ['Jane Smith', 'Engineer'],
            ['Mike Johnson', 'Engineer']
        ]
        result, error = string_comparison("Occupation", "Engineer", "ne", test_data)
        self.assertIsNone(error)
        self.assertIsNotNone(result)
        self.assertEqual(len(result), 0)  # No data rows (no header)
    
    def test_invalid_header_name(self):
        """Test filtering with an invalid header name"""
        result, error = string_comparison("InvalidColumn", "test", "ne", self.sample_data)
        self.assertIsNone(result)
        self.assertIsNotNone(error)
        self.assertIn("Header 'InvalidColumn' not found", error)
        self.assertIn("Available headers", error)
    
    def test_empty_data(self):
        """Test filtering with empty data"""
        result, error = string_comparison("Name", "test", "ne", [])
        self.assertIsNone(result)
        self.assertIsNotNone(error)
        self.assertEqual(error, "Data is empty or invalid")
    
    def test_none_data(self):
        """Test filtering with None data"""
        result, error = string_comparison("Name", "test", "ne", None)
        self.assertIsNone(result)
        self.assertIsNotNone(error)
        self.assertEqual(error, "Data is empty or invalid")
    
    def test_filter_returns_data_only(self):
        """Test that filtering returns only data rows (no header)"""
        result, error = string_comparison("Age", "28", "ne", self.sample_data)
        self.assertIsNone(error)
        self.assertEqual(len(result), 5)  # 5 rows without age 28 (no header)
        # Verify first result is data, not header
        self.assertNotEqual(result[0], ['Name', 'Age', 'City', 'Occupation'])
    
    def test_case_sensitive_matching(self):
        """Test that value matching is case-sensitive"""
        result, error = string_comparison("City", "boston", "ne", self.sample_data)  # lowercase
        self.assertIsNone(error)
        # Should return all rows since "boston" != "Boston"
        self.assertEqual(len(result), 6)  # All 6 data rows (no header)
    
    def test_exclude_by_age(self):
        """Test filtering by Age != '28'"""
        result, error = string_comparison("Age", "28", "ne", self.sample_data)
        self.assertIsNone(error)
        self.assertIsNotNone(result)
        self.assertEqual(len(result), 5)  # 5 rows (excluding John Doe who is 28, no header)
        # Verify no rows with Age 28 in results
        for row in result:
            self.assertNotEqual(row[1], '28')


class TestNumberComparison(unittest.TestCase):
    """Test cases for the number_comparison function"""
    
    def setUp(self):
        """Set up test data before each test"""
        self.sample_data = [
            ['Name', 'Age', 'Salary', 'Years'],
            ['John Doe', '28', '50000', '5'],
            ['Jane Smith', '34', '75000', '8'],
            ['Mike Johnson', '45', '90000', '15'],
            ['Emily Davis', '29', '55000', '3'],
            ['Robert Brown', '52', '120000', '25'],
            ['Sarah Wilson', '31', '60000', '7']
        ]
    
    def test_filter_age_equals(self):
        """Test filtering by Age == 28"""
        result, error = number_comparison("Age", "28", "eq", self.sample_data)
        self.assertIsNone(error)
        self.assertIsNotNone(result)
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0][0], 'John Doe')
    
    def test_filter_age_not_equals(self):
        """Test filtering by Age != 28"""
        result, error = number_comparison("Age", "28", "ne", self.sample_data)
        self.assertIsNone(error)
        self.assertIsNotNone(result)
        self.assertEqual(len(result), 5)  # All except John Doe
        for row in result:
            self.assertNotEqual(row[1], '28')
    
    def test_filter_age_greater_than(self):
        """Test filtering by Age > 30"""
        result, error = number_comparison("Age", "30", "gt", self.sample_data)
        self.assertIsNone(error)
        self.assertIsNotNone(result)
        self.assertEqual(len(result), 4)  # Jane, Mike, Robert, Sarah
        for row in result:
            self.assertGreater(float(row[1]), 30)
    
    def test_filter_age_greater_than_or_equal(self):
        """Test filtering by Age >= 31"""
        result, error = number_comparison("Age", "31", "gte", self.sample_data)
        self.assertIsNone(error)
        self.assertIsNotNone(result)
        self.assertEqual(len(result), 4)  # Jane, Mike, Robert, Sarah
        for row in result:
            self.assertGreaterEqual(float(row[1]), 31)
    
    def test_filter_age_less_than(self):
        """Test filtering by Age < 30"""
        result, error = number_comparison("Age", "30", "lt", self.sample_data)
        self.assertIsNone(error)
        self.assertIsNotNone(result)
        self.assertEqual(len(result), 2)  # John and Emily
        for row in result:
            self.assertLess(float(row[1]), 30)
    
    def test_filter_age_less_than_or_equal(self):
        """Test filtering by Age <= 29"""
        result, error = number_comparison("Age", "29", "lte", self.sample_data)
        self.assertIsNone(error)
        self.assertIsNotNone(result)
        self.assertEqual(len(result), 2)  # John and Emily
        for row in result:
            self.assertLessEqual(float(row[1]), 29)
    
    def test_filter_salary_greater_than(self):
        """Test filtering by Salary > 70000"""
        result, error = number_comparison("Salary", "70000", "gt", self.sample_data)
        self.assertIsNone(error)
        self.assertIsNotNone(result)
        self.assertEqual(len(result), 3)  # Jane (75000), Mike (90000), and Robert (120000)
    
    def test_filter_with_float_value(self):
        """Test filtering with float comparison value"""
        result, error = number_comparison("Age", "30.5", "gt", self.sample_data)
        self.assertIsNone(error)
        self.assertIsNotNone(result)
        self.assertEqual(len(result), 4)
    
    def test_invalid_operator(self):
        """Test that invalid operator returns error"""
        result, error = number_comparison("Age", "30", "invalid", self.sample_data)
        self.assertIsNone(result)
        self.assertIsNotNone(error)
        self.assertIn("Invalid operator", error)
    
    def test_invalid_header_name(self):
        """Test filtering with an invalid header name"""
        result, error = number_comparison("InvalidColumn", "30", "gt", self.sample_data)
        self.assertIsNone(result)
        self.assertIsNotNone(error)
        self.assertIn("Header 'InvalidColumn' not found", error)
        self.assertIn("Available headers", error)
    
    def test_non_numeric_comparison_value(self):
        """Test that non-numeric comparison value returns error"""
        result, error = number_comparison("Age", "not_a_number", "gt", self.sample_data)
        self.assertIsNone(result)
        self.assertIsNotNone(error)
        self.assertIn("not a valid number", error)
    
    def test_empty_data(self):
        """Test filtering with empty data"""
        result, error = number_comparison("Age", "30", "gt", [])
        self.assertIsNone(result)
        self.assertIsNotNone(error)
        self.assertEqual(error, "Data is empty or invalid")
    
    def test_none_data(self):
        """Test filtering with None data"""
        result, error = number_comparison("Age", "30", "gt", None)
        self.assertIsNone(result)
        self.assertIsNotNone(error)
        self.assertEqual(error, "Data is empty or invalid")
    
    def test_skip_non_numeric_rows(self):
        """Test that rows with non-numeric values in column are skipped"""
        test_data = [
            ['Name', 'Age'],
            ['John Doe', '28'],
            ['Jane Smith', 'unknown'],
            ['Mike Johnson', '45']
        ]
        result, error = number_comparison("Age", "30", "gt", test_data)
        self.assertIsNone(error)
        self.assertIsNotNone(result)
        self.assertEqual(len(result), 1)  # Only Mike, Jane is skipped
        self.assertEqual(result[0][0], 'Mike Johnson')
    
    def test_no_matches(self):
        """Test filtering with no matches"""
        result, error = number_comparison("Age", "100", "gt", self.sample_data)
        self.assertIsNone(error)
        self.assertIsNotNone(result)
        self.assertEqual(len(result), 0)
    
    def test_all_rows_match(self):
        """Test filtering where all rows match"""
        result, error = number_comparison("Age", "0", "gt", self.sample_data)
        self.assertIsNone(error)
        self.assertIsNotNone(result)
        self.assertEqual(len(result), 6)  # All rows
    
    def test_filter_returns_data_only(self):
        """Test that filtering returns only data rows (no header)"""
        result, error = number_comparison("Age", "28", "eq", self.sample_data)
        self.assertIsNone(error)
        self.assertEqual(len(result), 1)
        # Verify result is data row, not header
        self.assertEqual(result[0], ['John Doe', '28', '50000', '5'])


class TestGetSmallestOrLargestNumberFromHeader(unittest.TestCase):
    """Test cases for the get_smallest_or_largest_number_from_header function"""
    
    def setUp(self):
        """Set up test data before each test"""
        self.sample_data = [
            ['Name', 'Age', 'Salary', 'Years'],
            ['John Doe', '28', '50000', '5'],
            ['Jane Smith', '34', '75000', '8'],
            ['Mike Johnson', '45', '90000', '15'],
            ['Emily Davis', '29', '55000', '3'],
            ['Robert Brown', '52', '120000', '25'],
            ['Sarah Wilson', '31', '60000', '7']
        ]
    
    def test_get_smallest_age(self):
        """Test getting row with smallest age"""
        result, error = get_smallest_or_largest_number_from_header("Age", "smallest", self.sample_data)
        self.assertIsNone(error)
        self.assertIsNotNone(result)
        self.assertEqual(result[0], 'John Doe')
        self.assertEqual(result[1], '28')
    
    def test_get_largest_age(self):
        """Test getting row with largest age"""
        result, error = get_smallest_or_largest_number_from_header("Age", "largest", self.sample_data)
        self.assertIsNone(error)
        self.assertIsNotNone(result)
        self.assertEqual(result[0], 'Robert Brown')
        self.assertEqual(result[1], '52')
    
    def test_get_smallest_salary(self):
        """Test getting row with smallest salary"""
        result, error = get_smallest_or_largest_number_from_header("Salary", "smallest", self.sample_data)
        self.assertIsNone(error)
        self.assertIsNotNone(result)
        self.assertEqual(result[0], 'John Doe')
        self.assertEqual(result[2], '50000')
    
    def test_get_largest_salary(self):
        """Test getting row with largest salary"""
        result, error = get_smallest_or_largest_number_from_header("Salary", "largest", self.sample_data)
        self.assertIsNone(error)
        self.assertIsNotNone(result)
        self.assertEqual(result[0], 'Robert Brown')
        self.assertEqual(result[2], '120000')
    
    def test_get_smallest_years(self):
        """Test getting row with smallest years"""
        result, error = get_smallest_or_largest_number_from_header("Years", "smallest", self.sample_data)
        self.assertIsNone(error)
        self.assertIsNotNone(result)
        self.assertEqual(result[0], 'Emily Davis')
        self.assertEqual(result[3], '3')
    
    def test_get_largest_years(self):
        """Test getting row with largest years"""
        result, error = get_smallest_or_largest_number_from_header("Years", "largest", self.sample_data)
        self.assertIsNone(error)
        self.assertIsNotNone(result)
        self.assertEqual(result[0], 'Robert Brown')
        self.assertEqual(result[3], '25')
    
    def test_invalid_mode(self):
        """Test with invalid mode"""
        result, error = get_smallest_or_largest_number_from_header("Age", "invalid", self.sample_data)
        self.assertIsNone(result)
        self.assertIsNotNone(error)
        self.assertIn("Invalid mode", error)
    
    def test_invalid_header_name(self):
        """Test with invalid header name"""
        result, error = get_smallest_or_largest_number_from_header("InvalidColumn", "smallest", self.sample_data)
        self.assertIsNone(result)
        self.assertIsNotNone(error)
        self.assertIn("Header 'InvalidColumn' not found", error)
    
    def test_empty_data(self):
        """Test with empty data"""
        result, error = get_smallest_or_largest_number_from_header("Age", "smallest", [])
        self.assertIsNone(result)
        self.assertIsNotNone(error)
        self.assertEqual(error, "Data is empty or invalid")
    
    def test_none_data(self):
        """Test with None data"""
        result, error = get_smallest_or_largest_number_from_header("Age", "smallest", None)
        self.assertIsNone(result)
        self.assertIsNotNone(error)
        self.assertEqual(error, "Data is empty or invalid")
    
    def test_non_numeric_values(self):
        """Test with non-numeric values in column (naive check on first row)"""
        test_data = [
            ['Name', 'Age'],
            ['John Doe', 'unknown'],
            ['Jane Smith', '28'],
            ['Mike Johnson', '45']
        ]
        result, error = get_smallest_or_largest_number_from_header("Age", "smallest", test_data)
        self.assertIsNone(result)
        self.assertIsNotNone(error)
        self.assertIn("does not contain numeric data", error)
    
    def test_no_data_rows(self):
        """Test with only header row"""
        test_data = [['Name', 'Age']]
        result, error = get_smallest_or_largest_number_from_header("Age", "smallest", test_data)
        self.assertIsNone(result)
        self.assertIsNotNone(error)
        self.assertIn("No data rows found", error)
    
    def test_single_row(self):
        """Test with single data row"""
        test_data = [
            ['Name', 'Age'],
            ['John Doe', '28']
        ]
        result, error = get_smallest_or_largest_number_from_header("Age", "smallest", test_data)
        self.assertIsNone(error)
        self.assertIsNotNone(result)
        self.assertEqual(result, ['John Doe', '28'])
    
    def test_single_row_largest(self):
        """Test with single data row (largest mode)"""
        test_data = [
            ['Name', 'Age'],
            ['John Doe', '28']
        ]
        result, error = get_smallest_or_largest_number_from_header("Age", "largest", test_data)
        self.assertIsNone(error)
        self.assertIsNotNone(result)
        self.assertEqual(result, ['John Doe', '28'])
    
    def test_with_float_values(self):
        """Test with float values"""
        test_data = [
            ['Name', 'Rating'],
            ['Product A', '4.5'],
            ['Product B', '3.2'],
            ['Product C', '4.8']
        ]
        result, error = get_smallest_or_largest_number_from_header("Rating", "smallest", test_data)
        self.assertIsNone(error)
        self.assertIsNotNone(result)
        self.assertEqual(result[0], 'Product B')
        self.assertEqual(result[1], '3.2')
    
    def test_with_float_values_largest(self):
        """Test with float values (largest mode)"""
        test_data = [
            ['Name', 'Rating'],
            ['Product A', '4.5'],
            ['Product B', '3.2'],
            ['Product C', '4.8']
        ]
        result, error = get_smallest_or_largest_number_from_header("Rating", "largest", test_data)
        self.assertIsNone(error)
        self.assertIsNotNone(result)
        self.assertEqual(result[0], 'Product C')
        self.assertEqual(result[1], '4.8')
    
    def test_with_negative_numbers(self):
        """Test with negative numbers"""
        test_data = [
            ['Name', 'Balance'],
            ['Account A', '100'],
            ['Account B', '-50'],
            ['Account C', '200']
        ]
        result, error = get_smallest_or_largest_number_from_header("Balance", "smallest", test_data)
        self.assertIsNone(error)
        self.assertIsNotNone(result)
        self.assertEqual(result[0], 'Account B')
        self.assertEqual(result[1], '-50')
    
    def test_with_negative_numbers_largest(self):
        """Test with negative numbers (largest mode)"""
        test_data = [
            ['Name', 'Balance'],
            ['Account A', '100'],
            ['Account B', '-50'],
            ['Account C', '200']
        ]
        result, error = get_smallest_or_largest_number_from_header("Balance", "largest", test_data)
        self.assertIsNone(error)
        self.assertIsNotNone(result)
        self.assertEqual(result[0], 'Account C')
        self.assertEqual(result[1], '200')
    
    def test_with_duplicate_smallest_values(self):
        """Test with duplicate smallest values (returns first occurrence)"""
        test_data = [
            ['Name', 'Score'],
            ['Player A', '50'],
            ['Player B', '30'],
            ['Player C', '30'],
            ['Player D', '40']
        ]
        result, error = get_smallest_or_largest_number_from_header("Score", "smallest", test_data)
        self.assertIsNone(error)
        self.assertIsNotNone(result)
        self.assertEqual(result[1], '30')
        # Should return first occurrence
        self.assertEqual(result[0], 'Player B')
    
    def test_with_duplicate_largest_values(self):
        """Test with duplicate largest values (returns last occurrence after bubble sort)"""
        test_data = [
            ['Name', 'Score'],
            ['Player A', '50'],
            ['Player B', '30'],
            ['Player C', '50'],
            ['Player D', '40']
        ]
        result, error = get_smallest_or_largest_number_from_header("Score", "largest", test_data)
        self.assertIsNone(error)
        self.assertIsNotNone(result)
        self.assertEqual(result[1], '50')
        # Bubble sort is stable, so last occurrence of largest value ends up at the end
        self.assertEqual(result[0], 'Player C')
    
    def test_returns_complete_row(self):
        """Test that complete row is returned"""
        result, error = get_smallest_or_largest_number_from_header("Age", "smallest", self.sample_data)
        self.assertIsNone(error)
        self.assertEqual(len(result), 4)  # Should have all 4 columns
        self.assertEqual(result, ['John Doe', '28', '50000', '5'])


class TestGetNumericStatisticsFromHeader(unittest.TestCase):
    """Test cases for the get_numeric_statistics_from_header function"""
    
    def setUp(self):
        """Set up sample data for testing"""
        self.sample_data = [
            ['Name', 'Age', 'Salary', 'Experience'],
            ['John Doe', '28', '50000', '5'],
            ['Jane Smith', '34', '75000', '8'],
            ['Mike Johnson', '45', '100000', '15'],
            ['Emily Davis', '29', '60000', '6']
        ]
    
    def test_sum_basic(self):
        """Test basic sum calculation"""
        result, error = get_numeric_statistics_from_header("Age", "sum", self.sample_data)
        self.assertIsNone(error)
        self.assertEqual(result, 136.0)  # 28 + 34 + 45 + 29
    
    def test_sum_salary(self):
        """Test sum on salary column"""
        result, error = get_numeric_statistics_from_header("Salary", "sum", self.sample_data)
        self.assertIsNone(error)
        self.assertEqual(result, 285000.0)  # 50000 + 75000 + 100000 + 60000
    
    def test_avg_basic(self):
        """Test basic average calculation"""
        result, error = get_numeric_statistics_from_header("Age", "avg", self.sample_data)
        self.assertIsNone(error)
        self.assertEqual(result, 34.0)  # (28 + 34 + 45 + 29) / 4
    
    def test_avg_salary(self):
        """Test average on salary column"""
        result, error = get_numeric_statistics_from_header("Salary", "avg", self.sample_data)
        self.assertIsNone(error)
        self.assertEqual(result, 71250.0)  # 285000 / 4
    
    def test_avg_with_decimals(self):
        """Test average that results in decimal"""
        result, error = get_numeric_statistics_from_header("Experience", "avg", self.sample_data)
        self.assertIsNone(error)
        self.assertEqual(result, 8.5)  # (5 + 8 + 15 + 6) / 4
    
    def test_invalid_mode(self):
        """Test with invalid mode"""
        result, error = get_numeric_statistics_from_header("Age", "median", self.sample_data)
        self.assertIsNone(result)
        self.assertIsNotNone(error)
        self.assertIn("Invalid mode", error)
    
    def test_invalid_header(self):
        """Test with non-existent header"""
        result, error = get_numeric_statistics_from_header("InvalidColumn", "sum", self.sample_data)
        self.assertIsNone(result)
        self.assertIsNotNone(error)
        self.assertIn("not found", error)
    
    def test_empty_data(self):
        """Test with empty data"""
        result, error = get_numeric_statistics_from_header("Age", "sum", [])
        self.assertIsNone(result)
        self.assertIsNotNone(error)
        self.assertEqual(error, "Data is empty or invalid")
    
    def test_none_data(self):
        """Test with None data"""
        result, error = get_numeric_statistics_from_header("Age", "sum", None)
        self.assertIsNone(result)
        self.assertIsNotNone(error)
        self.assertEqual(error, "Data is empty or invalid")
    
    def test_non_numeric_column(self):
        """Test with non-numeric column"""
        result, error = get_numeric_statistics_from_header("Name", "sum", self.sample_data)
        self.assertIsNone(result)
        self.assertIsNotNone(error)
        self.assertIn("does not contain numeric data", error)
    
    def test_only_header_row(self):
        """Test with only header (no data rows)"""
        test_data = [['Name', 'Age']]
        result, error = get_numeric_statistics_from_header("Age", "sum", test_data)
        self.assertIsNone(result)
        self.assertIsNotNone(error)
        self.assertIn("No data rows found", error)
    
    def test_single_row_sum(self):
        """Test sum with single data row"""
        test_data = [
            ['Name', 'Age'],
            ['John Doe', '28']
        ]
        result, error = get_numeric_statistics_from_header("Age", "sum", test_data)
        self.assertIsNone(error)
        self.assertEqual(result, 28.0)
    
    def test_single_row_avg(self):
        """Test average with single data row"""
        test_data = [
            ['Name', 'Age'],
            ['John Doe', '28']
        ]
        result, error = get_numeric_statistics_from_header("Age", "avg", test_data)
        self.assertIsNone(error)
        self.assertEqual(result, 28.0)
    
    def test_sum_with_zeros(self):
        """Test sum with zero values"""
        test_data = [
            ['Name', 'Score'],
            ['Player A', '0'],
            ['Player B', '10'],
            ['Player C', '0']
        ]
        result, error = get_numeric_statistics_from_header("Score", "sum", test_data)
        self.assertIsNone(error)
        self.assertEqual(result, 10.0)
    
    def test_avg_with_zeros(self):
        """Test average with zero values"""
        test_data = [
            ['Name', 'Score'],
            ['Player A', '0'],
            ['Player B', '10'],
            ['Player C', '0']
        ]
        result, error = get_numeric_statistics_from_header("Score", "avg", test_data)
        self.assertIsNone(error)
        self.assertAlmostEqual(result, 3.333333, places=5)
    
    def test_sum_with_negative_numbers(self):
        """Test sum with negative numbers"""
        test_data = [
            ['Name', 'Balance'],
            ['Account A', '100'],
            ['Account B', '-50'],
            ['Account C', '25']
        ]
        result, error = get_numeric_statistics_from_header("Balance", "sum", test_data)
        self.assertIsNone(error)
        self.assertEqual(result, 75.0)
    
    def test_avg_with_negative_numbers(self):
        """Test average with negative numbers"""
        test_data = [
            ['Name', 'Balance'],
            ['Account A', '100'],
            ['Account B', '-50'],
            ['Account C', '25']
        ]
        result, error = get_numeric_statistics_from_header("Balance", "avg", test_data)
        self.assertIsNone(error)
        self.assertEqual(result, 25.0)


if __name__ == "__main__":
    unittest.main()

