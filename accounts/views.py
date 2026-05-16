from django.shortcuts import render,redirect
from accounts.forms import OnboardingForm
from django.db import transaction
from accounts.models import Account
from django.contrib.auth.decorators import login_required


@login_required
def onboarding(request):
    if hasattr(request.user, 'profile') and request.user.profile.profile_completed:
            return redirect('dashboard')
    if request.method == 'POST':
        
        form = OnboardingForm(request.POST, request.FILES)
        if form.is_valid():
            with transaction.atomic():
                profile = form.save(commit=False)
                profile.user = request.user
                profile.profile_completed = True
                profile.save()

                Account.objects.create(
                    user=request.user,
                    account_type=form.cleaned_data['account_type']
)
              
                return redirect('home')
    else:
        form = OnboardingForm()
    return render(request, 'onboarding.html', {'form': form})

