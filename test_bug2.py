"""
Test Bug #2: UI calls non-existent methods
"""

from src.bat_ui import BatUi
from src.business_logic import BusinessLogic
from src.data_mgmt import DataManager, Patron
from src.borrowable_item import BorrowableItem

def test_bug2_missing_methods():
    """
    Bug #2: bat_ui.py calls methods that don't exist in BusinessLogic

    bat_ui.py:172 calls: self.business_logic.borrow_item(patron, item)
    bat_ui.py:205 calls: self.business_logic.return_item(patron, item_id)

    But BusinessLogic class only has:
    - process_loan() instead of borrow_item()
    - process_return() instead of return_item()
    """
    print("\n" + "="*60)
    print("Bug #2: UI Calls Non-existent Methods")
    print("="*60)

    business_logic = BusinessLogic()

    print("\n[Check] Methods in BusinessLogic class:")
    methods = [method for method in dir(business_logic) if not method.startswith('_')]
    print(f"Available methods: {methods}")

    print("\n[Test] Attempting to call borrow_item() method...")
    if hasattr(business_logic, 'borrow_item'):
        print("✓ borrow_item() method exists")
    else:
        print("✗ BUG CONFIRMED: borrow_item() method does not exist!")
        print("  But bat_ui.py:172 attempts to call this method")

    print("\n[Test] Attempting to call return_item() method...")
    if hasattr(business_logic, 'return_item'):
        print("✓ return_item() method exists")
    else:
        print("✗ BUG CONFIRMED: return_item() method does not exist!")
        print("  But bat_ui.py:205 attempts to call this method")

    print("\n[Verify] Checking actual existing methods:")
    if hasattr(business_logic, 'process_loan'):
        print("✓ process_loan() method exists (should use this)")
    if hasattr(business_logic, 'process_return'):
        print("✓ process_return() method exists (should use this)")

    # Simulate actual call to trigger error
    print("\n[Simulate Error] Attempting to actually call non-existent method...")
    data_manager = DataManager()
    patron = Patron(1, "Test User", 25)
    item = BorrowableItem(1, "Test Book", "Fiction Book")

    data_manager.add_patron(patron)
    data_manager.add_item(item)

    try:
        result = business_logic.borrow_item(patron, item)
        print(f"✓ Call successful: {result}")
    except AttributeError as e:
        print(f"✗ AttributeError triggered: {e}")
        print(f"   This confirms the existence of Bug #2")

    print("\n" + "="*60)
    print("Bug #2 Details:")
    print("="*60)
    print("Location 1: src/bat_ui.py:172")
    print("Issue: self.business_logic.borrow_item(patron, item)")
    print("Should be: self.business_logic.process_loan(patron, item)")
    print()
    print("Location 2: src/bat_ui.py:205")
    print("Issue: self.business_logic.return_item(patron, item_id)")
    print("Should be: self.business_logic.process_return(patron, item_id)")
    print("="*60)

if __name__ == "__main__":
    test_bug2_missing_methods()
