from decimal import Decimal
from datetime import date

from django.db import transaction
from django.db.models import F

from accounts.models import Account
from transactions.models import Transaction, InterestLog

from user_transactions import generate_reference

def process_interest_transaction(account, period_start, period_end):

    if not account.is_active:   
        return None

    rate = account.account_type.interest_rate

    balance_before = account.balance

   

    interest_amount = (
        balance_before * rate
    ) / Decimal("100")

    if interest_amount <= 0:
        return None

    balance_after = balance_before + interest_amount

    reference = generate_reference()

    with transaction.atomic():

        Account.objects.filter(id=account.id).update(
            balance=F("balance") + interest_amount
        )

        txn = Transaction.objects.create(
            
            account=account,
            amount=interest_amount,
            transaction_type="interest",
            status="completed",
            reference=reference,
            balance_before=balance_before,
            balance_after=balance_after,
            description="Monthly interest credit"
        )

        interest_log = InterestLog.objects.create(
            account=account,
            account_type=account.account_type,
            interest_rate=rate,
            interest_amount=interest_amount,
            balance_before=balance_before,
            balance_after=balance_after,
            transaction=txn,
            reference=reference,
            period_start=period_start,
            period_end=period_end
        )

    return interest_log