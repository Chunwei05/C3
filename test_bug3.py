"""
Test Bug #3: Duplicate overdue fee calculation
"""

from datetime import datetime, timedelta
from src.business_logic import BusinessLogic
from src.data_mgmt import Patron
from src.borrowable_item import BorrowableItem

def test_bug3_duplicate_overdue_fees():
    """
    Bug #3: Incorrect overdue fee calculation in process_return

    business_logic.py:149 calculates overdue fees for ALL loans before returning item
    business_logic.py:155 adds these fees to patron's outstanding_fees

    Issue: If patron has multiple overdue items, each return will recalculate 
    fees for ALL items, causing duplicate charges.

    Example: patron borrows 2 books, both overdue by 1 day
    - Return book 1: calculates fees for 2 books (2 days × $1 = $2), adds to fees
    - Return book 2: calculates fees for remaining 1 book (1 day × $1 = $1), adds again
    - Total fees: $3, but should only be $2
    """
    print("\n" + "="*60)
    print("Bug #3: Duplicate Overdue Fee Calculation")
    print("="*60)

    # Create patron and items
    patron = Patron(1, "Test User", 25, outstanding_fees=0.0)
    item1 = BorrowableItem(1, "Book 1", "Fiction Book", num_copies=2)
    item2 = BorrowableItem(2, "Book 2", "Fiction Book", num_copies=2)

    # Add two overdue loans (both overdue by 1 day)
    past_date = datetime.now().date() - timedelta(days=1)
    patron.add_loan(item1, due_days=-1)  # Due yesterday
    patron.add_loan(item2, due_days=-1)  # Due yesterday

    print(f"\nInitial State:")
    print(f"  Patron: {patron._name}")
    print(f"  Outstanding fees: ${patron._outstanding_fees:.2f}")
    print(f"  Number of loans: {len(patron._loans)}")
    print(f"  Item 1 ID: {item1._id}")
    print(f"  Item 2 ID: {item2._id}")

    # Calculate initial overdue fees
    initial_overdue = patron.calculate_overdue_fees()
    print(f"\nCurrent total overdue fees: ${initial_overdue:.2f}")
    print(f"  (2 books × 1 day × $1.00 = $2.00)")

    business_logic = BusinessLogic()

    print("\n" + "-"*60)
    print("First Return (Book 1):")
    print("-"*60)

    # Return first book
    success1, message1, fees1 = business_logic.process_return(patron, item1._id)

    print(f"Return result: {success1}")
    print(f"Message: {message1}")
    print(f"Fees charged this time: ${fees1:.2f}")
    print(f"Patron's current outstanding_fees: ${patron._outstanding_fees:.2f}")
    print(f"Remaining loans: {len(patron._loans)}")

    print("\n" + "-"*60)
    print("Second Return (Book 2):")
    print("-"*60)

    # Return second book
    success2, message2, fees2 = business_logic.process_return(patron, item2._id)

    print(f"Return result: {success2}")
    print(f"Message: {message2}")
    print(f"Fees charged this time: ${fees2:.2f}")
    print(f"Patron's final outstanding_fees: ${patron._outstanding_fees:.2f}")
    print(f"Remaining loans: {len(patron._loans)}")

    print("\n" + "="*60)
    print("Fee Analysis:")
    print("="*60)
    total_fees_charged = fees1 + fees2
    print(f"First return fee: ${fees1:.2f}")
    print(f"Second return fee: ${fees2:.2f}")
    print(f"Total fees charged: ${total_fees_charged:.2f}")
    print(f"Patron's accumulated fees: ${patron._outstanding_fees:.2f}")
    print(f"\nExpected fees: $2.00 (2 books each overdue by 1 day)")

    if patron._outstanding_fees > 2.0:
        print(f"✗ BUG CONFIRMED: Actual charge ${patron._outstanding_fees:.2f} > Expected $2.00")
        print(f"   Overcharged by ${patron._outstanding_fees - 2.0:.2f}")
    else:
        print(f"✓ Fees correct: ${patron._outstanding_fees:.2f}")

    print("\n" + "="*60)
    print("Bug #3 Details:")
    print("="*60)
    print("Location: src/business_logic.py:149-155")
    print("Issue: patron.calculate_overdue_fees() calculates fees for ALL loans")
    print("       but fees are accumulated repeatedly when returning multiple items")
    print("\nRoot Cause:")
    print("  1. Line 149: Calculates total overdue fees for ALL patron's loans")
    print("  2. Line 155: Adds fees to patron._outstanding_fees")
    print("  3. When returning items, already-returned items' fees are recalculated")
    print("\nSuggested Fix:")
    print("  Calculate overdue fee only for the current item being returned,")
    print("  not for all items")
    print("="*60)

if __name__ == "__main__":
    test_bug3_duplicate_overdue_fees()
