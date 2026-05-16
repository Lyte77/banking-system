from django.db import models
from django.conf import settings
from decimal import Decimal
import uuid

User = settings.AUTH_USER_MODEL


def generate_reference():
    return f"TXN-{uuid.uuid4().hex[:12].upper()}"

class Transaction(models.Model):

    TRANSACTION_TYPES = [
        ("deposit", "Deposit"),
        ("withdrawal", "Withdrawal"),
        ("transfer", "Transfer"),
        ("interest", "Interest Credit"),
    ]

    STATUS_CHOICES = [
        ("pending", "Pending"),
        ("completed", "Completed"),
        ("failed", "Failed"),
        ("reversed", "Reversed"),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    
    account = models.ForeignKey("accounts.Account", on_delete=models.CASCADE, related_name="transactions")

    transaction_type = models.CharField(max_length=20, choices=TRANSACTION_TYPES)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="completed")

    amount = models.DecimalField(max_digits=14, decimal_places=2)
   

    balance_before = models.DecimalField(max_digits=14, decimal_places=2)
    balance_after = models.DecimalField(max_digits=14, decimal_places=2)

    reference = models.CharField(max_length=100, unique=True, default=generate_reference)

    description = models.TextField(blank=True, null=True)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["account", "-created_at"]),
        
            models.Index(fields=["transaction_type"]),
            models.Index(fields=["status"]),
            models.Index(fields=["reference"]),
        ]

    def __str__(self):
        return f"{self.transaction_type} - {self.amount}"
    


class InterestLog(models.Model):

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    account = models.ForeignKey(
        "accounts.Account",
        on_delete=models.CASCADE,
        related_name="interest_logs"
    )

    account_type = models.ForeignKey(
        "accounts.AccountType",
        on_delete=models.SET_NULL,
        null=True
    )

    interest_rate = models.DecimalField(max_digits=5, decimal_places=2)
    interest_amount = models.DecimalField(max_digits=14, decimal_places=2)

    balance_before = models.DecimalField(max_digits=14, decimal_places=2)
    balance_after = models.DecimalField(max_digits=14, decimal_places=2)

    transaction = models.OneToOneField(
        "transactions.Transaction",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="interest_log"
    )

    period_start = models.DateField()
    period_end = models.DateField()

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["account", "-created_at"]),
            models.Index(fields=["period_start", "period_end"]),
        ]

    def __str__(self):
        return f"Interest {self.interest_amount} on {self.account}"