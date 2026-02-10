from django.contrib.auth.decorators import login_required
from django.shortcuts import render

from leaderboard.models import LeaderboardEntry

QUESTIONS = [
	{"id": "q1", "text": "What is 2 + 2?", "answer": "4"},
	{"id": "q2", "text": "What is the capital of France?", "answer": "paris"},
	{"id": "q3", "text": "What color do you get by mixing red and blue?", "answer": "purple"},
	{"id": "q4", "text": "How many days are in a week?", "answer": "7"},
]


@login_required
def quiz_home(request):
	result = None
	if request.method == "POST":
		correct = 0
		for question in QUESTIONS:
			user_answer = request.POST.get(question["id"], "").strip().lower()
			if user_answer == question["answer"]:
				correct += 1

		awarded = correct * 10
		entry, _ = LeaderboardEntry.objects.get_or_create(user=request.user)
		if awarded:
			entry.xp += awarded
			entry.save(update_fields=["xp"])

		result = {"correct": correct, "awarded": awarded}

	return render(request, "quiz/quiz.html", {"questions": QUESTIONS, "result": result})
