"""
Main entry point for the BAT (Borrowing and Access Tracking) system.
"""
from src.bat_ui import BatUi
from src.business_logic import BusinessLogic
from src.data_mgmt import DataManager


def main():
    """
    Main function to run the BAT system.
    """
    data_manager = DataManager()
    business_logic = BusinessLogic()
    ui = BatUi(business_logic, data_manager)
    ui.main_menu()


if __name__ == "__main__":
    main()
