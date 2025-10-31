"""
Unit test for Bug #2 fix: Verify correct method calls in BatUi
"""

import pytest
from unittest.mock import Mock, patch, MagicMock
from src.bat_ui import BatUi
from src.business_logic import BusinessLogic
from src.data_mgmt import DataManager, Patron
from src.borrowable_item import BorrowableItem


class TestBug2Fix:
    """Test that Bug #2 (method name mismatch) is fixed"""

    def test_business_logic_has_correct_methods(self):
        """
        Verify that BusinessLogic has the correct method names.
        """
        business_logic = BusinessLogic()

        # Verify correct methods exist
        assert hasattr(business_logic, 'process_loan'), \
            "BusinessLogic should have process_loan method"
        assert hasattr(business_logic, 'process_return'), \
            "BusinessLogic should have process_return method"

        # Verify incorrect methods don't exist
        assert not hasattr(business_logic, 'borrow_item'), \
            "BusinessLogic should NOT have borrow_item method"
        assert not hasattr(business_logic, 'return_item'), \
            "BusinessLogic should NOT have return_item method (conflicts with Patron.return_item)"

    def test_borrow_item_ui_calls_process_loan(self):
        """
        Test that borrow_item() in BatUi calls process_loan() correctly.
        """
        # Create mocked dependencies
        mock_business_logic = Mock(spec=BusinessLogic)
        mock_data_manager = Mock(spec=DataManager)

        # Setup mock return values
        mock_business_logic.process_loan.return_value = (True, "Loan successful. Due in 14 days.")

        # Create patron and item
        patron = Patron(1, "Test User", 25)
        item = BorrowableItem(1, "Test Book", "Fiction Book")

        # Setup data manager mocks
        mock_data_manager._catalogue_data = {1: item}
        mock_data_manager._patron_data = {1: patron}

        # Create BatUi with mocked dependencies
        ui = BatUi(mock_business_logic, mock_data_manager)

        # Mock user input and search functions
        with patch('src.bat_ui.user_input.get_int_input', side_effect=[1, 1]), \
             patch('src.bat_ui.search.search_item_by_id', return_value=item), \
             patch('src.bat_ui.search.search_patron_by_id', return_value=patron), \
             patch('builtins.print'):

            # Call borrow_item
            ui.borrow_item()

            # Verify process_loan was called (not borrow_item)
            mock_business_logic.process_loan.assert_called_once_with(patron, item)

    def test_return_item_ui_calls_process_return(self):
        """
        Test that return_item() in BatUi calls process_return() correctly.
        """
        # Create mocked dependencies
        mock_business_logic = Mock(spec=BusinessLogic)
        mock_data_manager = Mock(spec=DataManager)

        # Setup mock return values
        mock_business_logic.process_return.return_value = (True, "Return successful. No fees.", 0.0)

        # Create patron with a loan
        patron = Patron(1, "Test User", 25)
        item = BorrowableItem(1, "Test Book", "Fiction Book")
        patron.add_loan(item, 14)

        # Setup data manager mocks
        mock_data_manager._patron_data = {1: patron}

        # Create BatUi with mocked dependencies
        ui = BatUi(mock_business_logic, mock_data_manager)

        # Mock user input and search functions
        with patch('src.bat_ui.user_input.get_int_input', side_effect=[1, 1]), \
             patch('src.bat_ui.search.search_patron_by_id', return_value=patron), \
             patch('builtins.print'):

            # Call return_item
            ui.return_item()

            # Verify process_return was called (not return_item from BusinessLogic)
            mock_business_logic.process_return.assert_called_once_with(patron, 1)

    def test_process_loan_returns_tuple(self):
        """
        Verify that process_loan returns a tuple of (bool, str).
        """
        business_logic = BusinessLogic()
        patron = Patron(1, "Test User", 25)
        item = BorrowableItem(1, "Test Book", "Fiction Book")

        result = business_logic.process_loan(patron, item)

        # Verify return type
        assert isinstance(result, tuple), "process_loan should return a tuple"
        assert len(result) == 2, "process_loan should return a 2-tuple"
        assert isinstance(result[0], bool), "First element should be bool"
        assert isinstance(result[1], str), "Second element should be str"

    def test_process_return_returns_tuple(self):
        """
        Verify that process_return returns a tuple of (bool, str, float).
        """
        business_logic = BusinessLogic()
        patron = Patron(1, "Test User", 25)
        item = BorrowableItem(1, "Test Book", "Fiction Book")
        patron.add_loan(item, 14)

        result = business_logic.process_return(patron, item._id)

        # Verify return type
        assert isinstance(result, tuple), "process_return should return a tuple"
        assert len(result) == 3, "process_return should return a 3-tuple"
        assert isinstance(result[0], bool), "First element should be bool"
        assert isinstance(result[1], str), "Second element should be str"
        assert isinstance(result[2], (int, float)), "Third element should be numeric"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
