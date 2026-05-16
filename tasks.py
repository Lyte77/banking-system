from celery import shared_task
from django.utils import timezone
from django.db import transaction
from decimal import Decimal
from datetime import datetime,date
import calendar


@shared_task(bind=True)
def calculate_monthly_interest(self):
    from accounts.models import Account
    from transactions.models import InterestLog 
    from transactions.services.interest import process_interest_transaction


    now = timezone.now()
    period_start = date(now.year, now.month, 1)
    days_in_months = calendar.monthrange(now.year, now.month)[1]
    period_end = date(now.year, now.month, days_in_months)

    accounts = Account.objects.filter(is_active=True).iterator(chunk_size=100)

    already_processed = set(InterestLog.objects.filter(
        period_start=period_start,
        period_end=period_end
    ).values_list("account_id", flat=True))


    for account in accounts:
        if account.id in already_processed:
            continue
        
        process_interest_transaction(
                account=account,
                period_start=period_start,
                period_end=period_end
            )

          
            


           


        