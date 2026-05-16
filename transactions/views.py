from django.shortcuts import render
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from .forms import TransactionForm
from .models import Transaction
from .services.user_transactions import process_transaction, generate_reference
from .exceptions import TransactionLimitError, InsufficientFunds
from accounts.models import Account
from django.utils import timezone
from datetime import datetime, timedelta
import time


# Create your views here.

def transaction_view(request, account_id, transaction_type,description=""):
    account = get_object_or_404(Account, id=account_id, user=request.user)
    form = TransactionForm(request.POST or None, account=account)

    if request.method == "POST" and form.is_valid():
        amount = form.cleaned_data["amount"]

        try:
            
           
    
           txn = process_transaction(account, amount, transaction_type)
           return redirect("transaction_detail", transaction_id=txn.id)
        
        except TransactionLimitError as e:
            form.add_error(None, str(e))
        except InsufficientFunds as e:
            form.add_error(None, str(e))
        except ValueError as e:
            form.add_error(None, str(e))
        except Exception:
            form.add_error(None, "Something went wrong. Try again.")


        
    return render(request, "transaction_form.html", {
        "form": form,
        "type": transaction_type
    })


@login_required
def transaction_report(request, account_id):
    
    account = get_object_or_404(
        Account,
        id=account_id,
        user=request.user 
    )

    
    start_str = request.GET.get("start")
    end_str = request.GET.get("end")

    
    now = timezone.now()

    if start_str and end_str:
        try:
            start_date = datetime.strptime(start_str, "%Y-%m-%d")
            end_date = datetime.strptime(end_str, "%Y-%m-%d")

           
            end_date = datetime.combine(end_date.date(), time.max)

           
            start_date = timezone.make_aware(start_date)
            end_date = timezone.make_aware(end_date)

        except ValueError:
            
            start_date = now - timedelta(days=30)
            end_date = now
    else:
        start_date = now - timedelta(days=30)
        end_date = now

    
    transactions = (
        Transaction.objects
        .filter(
            account=account,
            created_at__gte=start_date,
            created_at__lte=end_date
        )
        .select_related("account")  
        .order_by("-created_at")
    )
   
    return render(request, "transactions/report.html", {
        "account": account,
        "transactions": transactions,
        "start_date": start_date,
        "end_date": end_date,
        
    })