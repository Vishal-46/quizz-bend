# Django Project Guide (Beginner Friendly)

Welcome. This document explains the project step by step in simple English. It is written for someone new to Django.

## 1) What this project is (and why it exists)

This is a small learning project that shows how a real Django app can work end to end:

- A user registers with an email and password.
- The user logs in.
- The user answers quiz questions.
- Correct answers give XP.
- A leaderboard shows users ordered by total XP.

Think of it as a mini game system built on top of Django.

## 2) Overall workflow (Register -> Login -> Quiz -> XP -> Leaderboard)

Here is the flow in plain words:

1. Register page creates a new account.
2. Login page starts a session for that user.
3. Quiz page shows 4 questions.
4. The system checks answers and adds XP.
5. Leaderboard page shows all users by XP.

Simple diagram:

```
Register -> Login -> Quiz -> XP -> Leaderboard
```

## 3) Project architecture (apps and connections)

This project is split into 4 apps:

- core: main project settings and global URLs
- sign: registration and login pages
- quiz: quiz page and XP awarding
- leaderboard: XP storage and ranking page

The apps are connected in core/settings.py and core/urls.py:

```python
INSTALLED_APPS = [
    "core",
    "sign.apps.SignConfig",
    "quiz",
    "leaderboard",
]
```

```python
urlpatterns = [
    path("", include("sign.urls")),
    path("quiz/", include("quiz.urls")),
    path("leaderboard/", include("leaderboard.urls")),
    path("", include("django.contrib.auth.urls")),
]
```

So Django knows where each app is and which URLs belong to it.

## 4) Folder structure (simplified)

```
prototype/
  manage.py
  core/
    settings.py
    urls.py
    wsgi.py
    asgi.py
  sign/
    forms.py
    views.py
    urls.py
    signals.py
    templates/
      base.html
      register.html
      registration/
        login.html
  quiz/
    views.py
    urls.py
    templates/
      quiz/
        quiz.html
  leaderboard/
    models.py
    views.py
    urls.py
    templates/
      leaderboard/
        leaderboard.html
  db.sqlite3
```

## 5) Why each file exists

- manage.py: command helper (runserver, migrate, etc.)
- settings.py: project settings (apps, database, auth config)
- urls.py: maps URLs to views
- models.py: defines database tables using Django models
- views.py: Python functions that handle requests and return responses
- templates/: HTML files that render pages
- signals.py: runs automatic actions when a model is saved

## 6) How templates, views, URLs, and models connect

The chain looks like this:

1. URL -> 2. View -> 3. Model (database) -> 4. Template

Example for the quiz page:

- URL: quiz/ -> quiz.urls.py
- View: quiz_home in quiz/views.py
- Model: LeaderboardEntry (to store XP)
- Template: quiz/templates/quiz/quiz.html

## 7) Register page (how it was created)

Files involved:

- sign/forms.py
- sign/views.py
- sign/urls.py
- sign/templates/register.html

The form uses Django's UserCreationForm, but with email as the main value:

```python
class EmailRegistrationForm(UserCreationForm):
    email = forms.EmailField(required=True)

    class Meta:
        model = User
        fields = ("email", "password1", "password2")
```

The view creates the user and also creates a leaderboard entry:

```python
def register(request):
    if request.method == "POST":
        form = EmailRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            LeaderboardEntry.objects.get_or_create(user=user)
            return redirect("login")
```

## 8) Login page (how it was created)

The login page uses Django's built-in authentication view:

```python
path(
    "login/",
    auth_views.LoginView.as_view(template_name="registration/login.html"),
    name="login",
)
```

Django handles password checking, session creation, and redirects.

## 9) Quiz page (how it was created)

The quiz is a single page showing 4 questions:

```python
QUESTIONS = [
    {"id": "q1", "text": "What is 2 + 2?", "answer": "4"},
    {"id": "q2", "text": "What is the capital of France?", "answer": "paris"},
    {"id": "q3", "text": "What color do you get by mixing red and blue?", "answer": "purple"},
    {"id": "q4", "text": "How many days are in a week?", "answer": "7"},
]
```

The view checks each answer and calculates XP:

```python
correct = 0
for question in QUESTIONS:
    user_answer = request.POST.get(question["id"], "").strip().lower()
    if user_answer == question["answer"]:
        correct += 1

awarded = correct * 10
```

## 10) Leaderboard page (how it was created)

Leaderboard data is stored in a model with OneToOneField:

```python
class LeaderboardEntry(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    xp = models.IntegerField(default=0)
```

The leaderboard view orders users by XP:

```python
entries = LeaderboardEntry.objects.select_related("user").order_by("-xp", "user__username")
```

## 11) Database basics (migrations and ORM)

Django uses models to build database tables. The steps are:

1. Write or change models.py
2. Run `python manage.py makemigrations`
3. Run `python manage.py migrate`

Django creates tables and columns automatically. The ORM lets you read and write data like this:

```python
entry = LeaderboardEntry.objects.get(user=request.user)
entry.xp += 10
entry.save()
```

## 12) User authentication (passwords and sessions)

When a user registers:

- Django stores the password in a hashed form (not plain text).
- The User model stores the email and username.

When a user logs in:

- Django checks the hashed password.
- If correct, Django creates a session in the database.
- The browser keeps a session cookie that proves the user is logged in.

The login_required decorator protects pages like the quiz and leaderboard.

## 13) Profile model and OneToOneField

You asked about a Profile model connected to User with OneToOneField.

In this project, the XP is stored in LeaderboardEntry, which is also a OneToOneField to User. It works the same way a Profile model would:

```python
class LeaderboardEntry(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    xp = models.IntegerField(default=0)
```

If you ever want a Profile model instead, it would look like this:

```python
class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    xp = models.IntegerField(default=0)
```

## 14) Signals (automatic creation of user data)

Signals let Django run code when a model is saved.

Here a signal automatically creates a leaderboard entry when a user registers:

```python
@receiver(post_save, sender=User)
def create_profile(sender, instance, created, **kwargs):
    if created:
        LeaderboardEntry.objects.create(user=instance)
```

## 15) Quiz questions (storage and random)

Right now the questions are stored inside quiz/views.py as a Python list.

This is simple and good for learning. If you want random questions:

- Move questions into a database model (QuizQuestion)
- Use `order_by("?")` or Python random to pick a few

Example idea (not currently in the project):

```python
questions = QuizQuestion.objects.order_by("?")[:4]
```

## 16) How answers are checked

Each answer is compared with the correct answer:

```python
user_answer = request.POST.get(question["id"], "").strip().lower()
if user_answer == question["answer"]:
    correct += 1
```

Using `.strip().lower()` makes it case insensitive.

## 17) How XP is calculated and saved

Each correct answer gives 10 XP:

```python
awarded = correct * 10
entry.xp += awarded
entry.save(update_fields=["xp"])
```

This updates the leaderboard entry for the current user.

## 18) How the leaderboard updates

The leaderboard is always updated from the database, sorted by XP:

```python
entries = LeaderboardEntry.objects.select_related("user").order_by("-xp", "user__username")
```

When XP changes, the next page load shows the new order automatically.

## 19) What happens when the user clicks a button

Example: user clicks "Submit Answers" on the quiz page.

1. The browser sends a POST request to /quiz/.
2. Django finds the URL in quiz/urls.py.
3. The quiz_home view runs.
4. The view checks answers and updates XP.
5. The view returns the quiz template with the new result.
6. The page shows the XP message.

## 20) Tips for beginners

- Start by reading urls.py and views.py.
- Then open templates to see how HTML is rendered.
- Keep models.py simple until you understand the basics.
- Use Django admin later if you want to manage questions visually.

---

If you want, I can also add database models for questions, random quiz selection, and a full admin interface.