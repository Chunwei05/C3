"""
Test Bug #1: BatUi initialization parameter order error
"""

from src.bat_ui import BatUi
from src.business_logic import BusinessLogic
from src.data_mgmt import DataManager

def test_bug1_parameter_order():
    """
    Bug #1: Parameter order mismatch between bat.py:15 and bat_ui.py:14

    bat.py:15 calls: BatUi(data_manager, business_logic)
    bat_ui.py:14 defines: __init__(self, business_logic, data_manager)

    This causes parameter position confusion.
    """
    print("\n" + "="*60)
    print("Bug #1: BatUi Initialization Parameter Order Error")
    print("="*60)

    data_manager = DataManager()
    business_logic = BusinessLogic()

    # Incorrect calling method (as in bat.py:15)
    print("\n[Test] Using incorrect parameter order from bat.py...")
    print("Call: BatUi(data_manager, business_logic)")

    try:
        ui_wrong = BatUi(data_manager, business_logic)
        print(f"✓ Created successfully (but parameters are swapped)")
        print(f"  Type of ui_wrong.business_logic: {type(ui_wrong.business_logic)}")
        print(f"  Type of ui_wrong.data_manager: {type(ui_wrong.data_manager)}")

        # Verify parameters are indeed swapped
        if isinstance(ui_wrong.business_logic, DataManager):
            print("\n✗ BUG CONFIRMED: business_logic position contains DataManager object!")
        if isinstance(ui_wrong.data_manager, BusinessLogic):
            print("✗ BUG CONFIRMED: data_manager position contains BusinessLogic object!")

    except Exception as e:
        print(f"✗ Creation failed: {e}")

    # Correct calling method
    print("\n[Comparison] Using correct parameter order...")
    print("Call: BatUi(business_logic, data_manager)")

    try:
        ui_correct = BatUi(business_logic, data_manager)
        print(f"✓ Created successfully")
        print(f"  Type of ui_correct.business_logic: {type(ui_correct.business_logic)}")
        print(f"  Type of ui_correct.data_manager: {type(ui_correct.data_manager)}")

        # Verify parameters are correct
        if isinstance(ui_correct.business_logic, BusinessLogic):
            print("\n✓ CORRECT: business_logic position contains BusinessLogic object")
        if isinstance(ui_correct.data_manager, DataManager):
            print("✓ CORRECT: data_manager position contains DataManager object")

    except Exception as e:
        print(f"✗ Creation failed: {e}")

    print("\n" + "="*60)
    print("Bug #1 Details:")
    print("="*60)
    print("Location: src/bat.py:15")
    print("Issue: BatUi(data_manager, business_logic)")
    print("Should be: BatUi(business_logic, data_manager)")
    print("="*60)

if __name__ == "__main__":
    test_bug1_parameter_order()
