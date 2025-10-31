"""
Unit test for Bug #3 fix: Verify correct overdue fee calculation
"""

import pytest
from datetime import datetime, timedelta
from src.business_logic import BusinessLogic
from src.data_mgmt import Patron
from src.borrowable_item import BorrowableItem


class TestBug3Fix:
    """Test that Bug #3 (duplicate overdue fee calculation) is fixed"""

    def test_single_overdue_item_return(self):
        """
        Test that returning a single overdue item charges the correct fee.
        """
        patron = Patron(1, "Test User", 25, outstanding_fees=0.0)
        item = BorrowableItem(1, "Test Book", "Fiction Book", num_copies=2)

        # Add overdue loan (1 day overdue)
        patron.add_loan(item, due_days=-1)

        business_logic = BusinessLogic()

        # Return the item
        success, message, fees = business_logic.process_return(patron, item._id)

        # Verify return was successful
        assert success is True, "Return should be successful"

        # Verify correct fee was charged
        assert fees == 1.0, f"Should charge $1.00 for 1 day overdue, but charged ${fees:.2f}"

        # Verify patron's outstanding fees
        assert patron._outstanding_fees == 1.0, \
            f"Patron should have $1.00 outstanding fees, but has ${patron._outstanding_fees:.2f}"

    def test_multiple_overdue_items_no_duplicate_fees(self):
        """
        Test that returning multiple overdue items doesn't result in duplicate charges.

        This is the main test for Bug #3.
        """
        patron = Patron(1, "Test User", 25, outstanding_fees=0.0)
        item1 = BorrowableItem(1, "Book 1", "Fiction Book", num_copies=2)
        item2 = BorrowableItem(2, "Book 2", "Fiction Book", num_copies=2)

        # Add two overdue loans (both 1 day overdue)
        patron.add_loan(item1, due_days=-1)
        patron.add_loan(item2, due_days=-1)

        business_logic = BusinessLogic()

        # Return first item
        success1, message1, fees1 = business_logic.process_return(patron, item1._id)

        assert success1 is True, "First return should be successful"
        assert fees1 == 1.0, f"First return should charge $1.00, but charged ${fees1:.2f}"
        assert patron._outstanding_fees == 1.0, \
            f"After first return, patron should have $1.00 fees, but has ${patron._outstanding_fees:.2f}"

        # Return second item
        success2, message2, fees2 = business_logic.process_return(patron, item2._id)

        assert success2 is True, "Second return should be successful"
        assert fees2 == 1.0, f"Second return should charge $1.00, but charged ${fees2:.2f}"
        assert patron._outstanding_fees == 2.0, \
            f"After second return, patron should have $2.00 total fees, but has ${patron._outstanding_fees:.2f}"

        # Total fees should be exactly $2.00 (not $3.00 as in the bug)
        total_fees_charged = fees1 + fees2
        assert total_fees_charged == 2.0, \
            f"Total fees charged should be $2.00, but was ${total_fees_charged:.2f}"

    def test_multiple_overdue_items_different_days(self):
        """
        Test returning multiple items with different overdue periods.
        """
        patron = Patron(1, "Test User", 25, outstanding_fees=0.0)
        item1 = BorrowableItem(1, "Book 1", "Fiction Book", num_copies=2)
        item2 = BorrowableItem(2, "Book 2", "Fiction Book", num_copies=2)

        # Add loans with different overdue periods
        patron.add_loan(item1, due_days=-2)  # 2 days overdue
        patron.add_loan(item2, due_days=-3)  # 3 days overdue

        business_logic = BusinessLogic()

        # Return first item (2 days overdue)
        success1, message1, fees1 = business_logic.process_return(patron, item1._id)

        assert success1 is True
        assert fees1 == 2.0, f"First item should charge $2.00, but charged ${fees1:.2f}"
        assert patron._outstanding_fees == 2.0

        # Return second item (3 days overdue)
        success2, message2, fees2 = business_logic.process_return(patron, item2._id)

        assert success2 is True
        assert fees2 == 3.0, f"Second item should charge $3.00, but charged ${fees2:.2f}"
        assert patron._outstanding_fees == 5.0, \
            f"Total fees should be $5.00, but is ${patron._outstanding_fees:.2f}"

    def test_on_time_return_no_fees(self):
        """
        Test that returning an item on time doesn't charge any fees.
        """
        patron = Patron(1, "Test User", 25, outstanding_fees=0.0)
        item = BorrowableItem(1, "Test Book", "Fiction Book", num_copies=2)

        # Add loan that's not yet due
        patron.add_loan(item, due_days=7)

        business_logic = BusinessLogic()

        # Return the item
        success, message, fees = business_logic.process_return(patron, item._id)

        assert success is True
        assert fees == 0.0, f"On-time return should have no fees, but charged ${fees:.2f}"
        assert patron._outstanding_fees == 0.0
        assert "No fees" in message

    def test_mixed_overdue_and_on_time_returns(self):
        """
        Test scenario with both overdue and on-time items.
        """
        patron = Patron(1, "Test User", 25, outstanding_fees=0.0)
        item1 = BorrowableItem(1, "Book 1", "Fiction Book", num_copies=2)
        item2 = BorrowableItem(2, "Book 2", "Fiction Book", num_copies=2)

        # Add one overdue and one on-time loan
        patron.add_loan(item1, due_days=-1)  # 1 day overdue
        patron.add_loan(item2, due_days=7)   # Due in 7 days

        business_logic = BusinessLogic()

        # Return overdue item
        success1, message1, fees1 = business_logic.process_return(patron, item1._id)

        assert success1 is True
        assert fees1 == 1.0
        assert patron._outstanding_fees == 1.0

        # Return on-time item
        success2, message2, fees2 = business_logic.process_return(patron, item2._id)

        assert success2 is True
        assert fees2 == 0.0
        assert patron._outstanding_fees == 1.0, \
            "Total fees should still be $1.00 after returning on-time item"

    def test_no_duplicate_calculation_for_already_outstanding_fees(self):
        """
        Test that existing outstanding fees are not affected by new returns.
        """
        # Patron starts with existing outstanding fees
        patron = Patron(1, "Test User", 25, outstanding_fees=5.0)
        item = BorrowableItem(1, "Test Book", "Fiction Book", num_copies=2)

        # Add overdue loan
        patron.add_loan(item, due_days=-2)  # 2 days overdue

        business_logic = BusinessLogic()

        # Return the item
        success, message, fees = business_logic.process_return(patron, item._id)

        assert success is True
        assert fees == 2.0, "New overdue fee should be $2.00"

        # Total fees should be original $5.00 + new $2.00 = $7.00
        assert patron._outstanding_fees == 7.0, \
            f"Total fees should be $7.00 (5 existing + 2 new), but is ${patron._outstanding_fees:.2f}"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
