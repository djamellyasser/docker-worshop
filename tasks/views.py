from urllib.parse import urlencode

from django.contrib import messages
from django.db.models import Count, Q
from django.http import HttpResponseBadRequest
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.http import require_http_methods, require_POST

from .forms import SORT_FIELDS, TaskFilterForm, TaskForm
from .models import Task


def filter_state(request):
    # Accept the original dashboard's explicit "all" filter in old bookmarks.
    params = request.GET.copy()
    if params.get("status") == "all":
        params.pop("status")
    params.setdefault("sort", "newest")
    form = TaskFilterForm(params)
    form.is_valid()
    filters = form.cleaned_data
    query = urlencode({key: value for key, value in filters.items() if value and (key != "sort" or value != "newest")})
    return form, filters, f"?{query}" if query else ""


def back_to_dashboard(request):
    _, _, query = filter_state(request)
    return redirect(f"{reverse('tasks:dashboard')}{query}")


@require_http_methods(["GET", "HEAD", "POST"])
def dashboard(request):
    if request.method == "POST":
        return create_task(request)

    filter_form, filters, query = filter_state(request)
    tasks = Task.objects.all()
    counts = tasks.aggregate(
        total=Count("pk"),
        completed=Count("pk", filter=Q(status=Task.Status.COMPLETED)),
        pending=Count("pk", filter=Q(status=Task.Status.PENDING)),
        in_progress=Count("pk", filter=Q(status=Task.Status.IN_PROGRESS)),
    )

    search = filters.get("q")
    status = filters.get("status")
    priority = filters.get("priority")
    if search:
        tasks = tasks.filter(title__icontains=search)
    if status:
        tasks = tasks.filter(status=status)
    if priority:
        tasks = tasks.filter(priority=priority)
    tasks = tasks.order_by(*SORT_FIELDS[filters.get("sort") or "newest"])

    return render(request, "tasks/dashboard.html", {
        "tasks": tasks,
        "counts": counts,
        "completion": round(counts["completed"] * 100 / counts["total"]) if counts["total"] else 0,
        "filter_form": filter_form,
        "has_filters": bool(search or status or priority),
        "status_choices": Task.Status.choices,
        "today": timezone.localdate(),
        "query": query,
        "active_page": status or "dashboard",
    })


@require_http_methods(["GET", "HEAD", "POST"])
def create_task(request):
    form = TaskForm(request.POST if request.method == "POST" else None)
    if request.method == "POST":
        if form.is_valid():
            form.save()
            messages.success(request, "Task created.")
            return redirect("tasks:dashboard")
        messages.error(request, "Check the highlighted fields and try again.")
    return render(request, "tasks/task_form.html", {"form": form, "active_page": "create"})


@require_http_methods(["GET", "HEAD", "POST"])
def edit_task(request, pk):
    task = get_object_or_404(Task, pk=pk)
    form = TaskForm(request.POST if request.method == "POST" else None, instance=task)
    if request.method == "POST":
        if form.is_valid():
            if form.changed_data:
                task = form.save(commit=False)
                task.save(update_fields=form.changed_data)
            messages.success(request, "Task updated.")
            return back_to_dashboard(request)
        messages.error(request, "Check the highlighted fields and try again.")
    _, _, query = filter_state(request)
    return render(request, "tasks/task_form.html", {"form": form, "task": task, "query": query})


@require_POST
def update_status(request, pk):
    task = get_object_or_404(Task, pk=pk)
    status = request.POST.get("status")
    if status not in Task.Status.values:
        return HttpResponseBadRequest("Choose a valid task status.")
    task.status = status
    task.save(update_fields=["status"])
    messages.success(request, "Task status updated.")
    return back_to_dashboard(request)


@require_http_methods(["GET", "HEAD", "POST"])
def delete_task(request, pk):
    task = get_object_or_404(Task, pk=pk)
    if request.method == "POST":
        task.delete()
        messages.success(request, "Task deleted.")
        return back_to_dashboard(request)
    _, _, query = filter_state(request)
    return render(request, "tasks/delete.html", {"task": task, "query": query})
