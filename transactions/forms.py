from .models import Transaction
from django import forms




class TransactionForm(forms.Form):
     amount = forms.DecimalField(min_value=0.01)
     description = forms.CharField(required=False, widget=forms.Textarea)

     def __init__(self, *args, **kwargs):
        self.account = kwargs.pop("account") 
        super().__init__(*args, **kwargs)
   
   
     def clean_amount(self):
        cleaned_data = super().clean()

        amount = cleaned_data.get("amount")
       

        if not self.account:
            raise forms.ValidationError("Account context is required.")

        if not amount:
            return cleaned_data

       
        account_type = self.account.account_type
       

        if amount < account_type.min_transaction_amount:
            raise forms.ValidationError("Amount below minimum limit.")

        if amount > account_type.max_transaction_amount:
            raise forms.ValidationError("Amount exceeds maximum limit.")

       
        return cleaned_data