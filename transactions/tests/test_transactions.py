from decimal import Decimal

from django.test import TestCase
from datetime import date

from accounts.models import (
    Account,
    AccountType,
   
)
from transactions.models import Transaction,InterestLog
from tasks import calculate_monthly_interest
from transactions.services.user_transactions import process_transaction
from transactions.services.interest import process_interest_transaction

from transactions.exceptions import (
    TransactionLimitError,
    InsufficientFunds
)
from django.contrib.auth import get_user_model

User = get_user_model()


class ProcessTransactionTests(TestCase):

    def setUp(self):

        self.user = User.objects.create_user(
            email="test@example.com",
            password="testpassword123"
        )

        self.account_type = AccountType.objects.create(
            name="Savings",
            min_transaction_amount=Decimal("100"),
            max_transaction_amount=Decimal("100000"),
            interest_rate=Decimal("5.00")
        )

        self.account = Account.objects.create(
            user=self.user,
            balance=Decimal("5000"),
            status="active",
            account_type=self.account_type
        )

        
    def test_deposit_successfully_processed(self):

        txn = process_transaction(
            account=self.account,
            amount=Decimal("1000"),
            transaction_type="deposit"
        )

        self.account.refresh_from_db()

        self.assertEqual(self.account.balance, Decimal("6000"))

        self.assertEqual(txn.transaction_type, "deposit")

        self.assertEqual(txn.balance_after, Decimal("6000"))

        self.assertEqual(
            Transaction.objects.count(),
            1
        )

    
    def test_valid_withdrawal(self):
        
        tnx = process_transaction(
            account= self.account,
            amount=Decimal("1000"),
            transaction_type='withdrawal'
        )

        self.account.refresh_from_db()

        self.assertEqual(self.account.balance,Decimal("4000"))
        self.assertEqual(tnx.transaction_type, 'withdrawal')
        self.assertEqual(tnx.balance_after, Decimal("4000"))
        self.assertEqual(
            Transaction.objects.count(),
            1
        )

    def test_inactive_account_raises_error(self):

        self.account.is_active = False
        self.account.save()

        with self.assertRaises(ValueError):

            process_transaction(
                account=self.account,
                amount=Decimal("500"),
                transaction_type="deposit"
            )

    def test_insufficient_balance(self):
        with self.assertRaises(InsufficientFunds):

            process_transaction(
                account=self.account,
                amount=Decimal("10000"),
                transaction_type="withdrawal"
            )
    
    def test_below_minimum_amount(self):
        with self.assertRaises(TransactionLimitError):
            process_transaction(
                account=self.account,
                amount=Decimal("50"),
                transaction_type="deposit"
            )

    def test_above_maximum_amount(self):
        with self.assertRaises(TransactionLimitError):
            process_transaction(
                account=self.account,
                amount=Decimal("500000"),
                transaction_type="deposit"
            )

    def test_balance_before_is_snapshotted(self):
        tnx = process_transaction(
            account = self.account,
            amount= Decimal("1000"),
            transaction_type='deposit',

           

        )

        self.account.refresh_from_db()
        self.assertEqual(tnx.balance_after, Decimal("6000"))
        self.assertEqual(tnx.balance_before, Decimal("5000"))


    def test_interest_transaction(self):
        interest_log = process_interest_transaction(
        account=self.account,
        period_start=date(2026, 4, 1),
        period_end=date(2026, 4, 30)
    )

        self.account.refresh_from_db()

        self.assertEqual(
                self.account.balance,
                Decimal("5250")
            )

        self.assertEqual(
                interest_log.interest_amount,
                Decimal("250")
            )

        self.assertEqual(
                Transaction.objects.count(),
                1
            )

        self.assertEqual(
                InterestLog.objects.count(),
                1
            )



    def test_interest_skipped_for_zero_balance(self):
        account =  self.account
        account.balance = Decimal("0")
        account.save()

        interest_log = process_interest_transaction(
            account=account,
            period_start=date(2026, 4, 1),
            period_end=date(2026, 4, 30)
        )

        self.assertIsNone(interest_log)
        self.assertEqual(InterestLog.objects.count(), 0)
        self.assertEqual(Transaction.objects.count(), 0)

    def test_idempotency(self):
        calculate_monthly_interest()
        calculate_monthly_interest()

        self.assertEqual(InterestLog.objects.count(), 1)
   