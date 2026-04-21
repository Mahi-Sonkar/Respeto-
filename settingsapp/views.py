from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from .models import StoreSettings
from .forms import StoreSettingsForm

@login_required
def settings_view(request):
    obj = StoreSettings.get_solo()
    if request.method == 'POST':
        form = StoreSettingsForm(request.POST, request.FILES, instance=obj)
        if form.is_valid():
            form.save()
            return redirect('settings')
    else:
        form = StoreSettingsForm(instance=obj)
    return render(request, 'settingsapp/settings.html', {'form': form})
