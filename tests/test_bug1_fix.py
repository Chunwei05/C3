"""
Unit test for Bug #1 fix: Verify correct parameter order in BatUi initialization
"""

import pytest
from src.bat_ui import BatUi
from src.business_logic import BusinessLogic
from src.data_mgmt import DataManager


class TestBug1Fix:
    """Test that Bug #1 (parameter order) is fixed"""

    def test_batui_initialization_correct_order(self):
        """
        Test that BatUi is initialized with correct parameter order.

        The correct order should be: BatUi(business_logic, data_manager)
        """
        data_manager = DataManager()
        business_logic = BusinessLogic()

        # Create BatUi with correct parameter order
        ui = BatUi(business_logic, data_manager)

        # Verify that business_logic is actually a BusinessLogic instance
        assert isinstance(ui.business_logic, BusinessLogic), \
            "ui.business_logic should be a BusinessLogic instance"

        # Verify that data_manager is actually a DataManager instance
        assert isinstance(ui.data_manager, DataManager), \
            "ui.data_manager should be a DataManager instance"

    def test_batui_has_correct_attributes(self):
        """
        Test that BatUi instance has the correct attributes set.
        """
        data_manager = DataManager()
        business_logic = BusinessLogic()

        ui = BatUi(business_logic, data_manager)

        # Check that attributes exist
        assert hasattr(ui, 'business_logic'), "BatUi should have business_logic attribute"
        assert hasattr(ui, 'data_manager'), "BatUi should have data_manager attribute"

        # Check that attributes are not swapped
        assert ui.business_logic is business_logic, \
            "ui.business_logic should reference the same BusinessLogic instance"
        assert ui.data_manager is data_manager, \
            "ui.data_manager should reference the same DataManager instance"

    def test_main_function_creates_ui_correctly(self):
        """
        Test that the main() function in bat.py creates BatUi with correct parameters.

        This is an integration test to ensure bat.py uses the correct parameter order.
        """
        from src.bat import main
        from unittest.mock import patch

        # Mock BatUi to capture initialization parameters
        with patch('src.bat.BatUi') as MockBatUi:
            mock_ui_instance = MockBatUi.return_value
            mock_ui_instance.main_menu = lambda: None  # Mock the main_menu method

            # Call main() which should create BatUi with correct order
            try:
                main()
            except AttributeError:
                # This might happen if load_data/save_data don't exist, which is ok for this test
                pass

            # Verify BatUi was called with correct parameter order
            assert MockBatUi.call_count == 1, "BatUi should be instantiated once"

            # Get the arguments passed to BatUi
            call_args = MockBatUi.call_args[0]

            # First argument should be BusinessLogic
            assert isinstance(call_args[0], BusinessLogic), \
                "First argument should be BusinessLogic instance"

            # Second argument should be DataManager
            assert isinstance(call_args[1], DataManager), \
                "Second argument should be DataManager instance"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
