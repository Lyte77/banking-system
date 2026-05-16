from ..models import  Transaction
from accounts.models import Account
from django.db import transaction
from django.db.models import F
import uuid
from ..exceptions import TransactionLimitError, InsufficientFunds


def generate_reference():
    return f"TXN-{uuid.uuid4().hex[:12].upper()}"


def process_transaction(account, amount, transaction_type,description=""):
    
    if not account.is_active:
       raise ValueError("Account is inactive")
    
    if amount < account.account_type.min_transaction_amount:
        raise TransactionLimitError("Amount below minimum limit")
    
    if amount > account.account_type.max_transaction_amount:
                raise TransactionLimitError("Amount exceeds maximum limit")
    
    balance_before = account.balance

    if transaction_type == 'withdrawal':
        if amount > account.balance:
            raise InsufficientFunds("Insufficient balance")
       
        
        balance_after = account.balance - amount
    else:
        balance_after = account.balance + amount

    reference = generate_reference()
    
    with transaction.atomic():
        if transaction_type == 'withdrawal':
            

            Account.objects.filter(id=account.id).update(
            balance=F('balance') - amount
        )          
        if transaction_type == 'deposit':
            
              Account.objects.filter(id=account.id).update(
            balance=F('balance') + amount
        )
        txn = Transaction.objects.create(
            account=account,
            amount=amount,
            transaction_type=transaction_type,
            status="completed",
            reference=reference,
            balance_after = balance_after,
            balance_before = balance_before,
            description = description

        
        )   
    return txn


