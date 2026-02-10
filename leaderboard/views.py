from django.contrib.auth.decorators import login_required
from django.shortcuts import render

from .models import LeaderboardEntry


@login_required
def leaderboard_view(request):
	entries = LeaderboardEntry.objects.select_related("user").order_by("-xp", "user__username")
	return render(request, "leaderboard/leaderboard.html", {"entries": entries})
