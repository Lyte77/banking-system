from django.shortcuts import redirect
from django.urls import reverse

class OnboardingMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        exempt_urls = ['/accounts/login/', 
                       '/accounts/signup/', 
                       '/accounts/onboarding/',
                       '/admin/',
                         '/static/',
                       ]
        if request.path not in exempt_urls:
            if request.user.is_authenticated:
                if not hasattr(request.user, 'profile') or not request.user.profile.profile_completed:
                    return redirect('onboarding')
        
        response = self.get_response(request)

        return response