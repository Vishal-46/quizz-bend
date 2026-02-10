from django.shortcuts import render, redirect

from leaderboard.models import LeaderboardEntry
from .forms import EmailRegistrationForm


def register(request):
    if request.method == "POST":
        form = EmailRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            LeaderboardEntry.objects.get_or_create(user=user)
            return redirect("login")
    else:
        form = EmailRegistrationForm()

    return render(request, "register.html", {"form": form})
