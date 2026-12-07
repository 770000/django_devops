from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render

from .forms import RegisterForm
from .models import ClickScore


def home(request):
    return render(request, "home.html")


def register(request):
    if request.user.is_authenticated:
        return redirect("clicker")

    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            ClickScore.objects.create(user=user)
            login(request, user)
            return redirect("clicker")
    else:
        form = RegisterForm()

    return render(request, "registration/register.html", {"form": form})


@login_required
def clicker(request):
    score, _ = ClickScore.objects.get_or_create(user=request.user)

    if request.method == "POST":
        score.score += 1
        score.save(update_fields=["score", "updated_at"])
        return redirect("clicker")

    leaders = ClickScore.objects.select_related("user").order_by("-score")[:10]

    return render(request, "clicker.html", {
        "score": score.score,
        "leaders": leaders,
    })
