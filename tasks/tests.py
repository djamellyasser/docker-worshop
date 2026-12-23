from datetime import timedelta

from django.db import connection
from django.db.migrations.executor import MigrationExecutor
from django.test import Client, TestCase, TransactionTestCase
from django.urls import reverse
from django.utils import timezone

from .models import Task


class TaskTests(TestCase):
    def setUp(self):
        self.dashboard = reverse("tasks:dashboard")
        self.create = reverse("tasks:create")
        self.task_data = {
            "title": "Pack for the workshop",
            "description": "Bring a laptop.",
            "priority": Task.Priority.HIGH,
            "status": Task.Status.PENDING,
            "due_date": "2027-01-15",
        }

    def test_create_task(self):
        response = self.client.post(self.create, self.task_data, follow=True)
        self.assertRedirects(response, self.dashboard)
        self.assertContains(response, "Task created.")
        task = Task.objects.get()
        self.assertEqual(task.title, "Pack for the workshop")
        self.assertEqual(task.description, "Bring a laptop.")
        self.assertEqual(task.priority, Task.Priority.HIGH)
        self.assertEqual(task.status, Task.Status.PENDING)
        self.assertEqual(task.due_date.isoformat(), "2027-01-15")
        self.assertIsNotNone(task.created_at)

    def test_invalid_task_shows_errors(self):
        response = self.client.post(self.create, {**self.task_data, "title": "  ", "due_date": "bad"})
        self.assertFormError(response.context["form"], "title", "This field is required.")
        self.assertFormError(response.context["form"], "due_date", "Enter a valid date.")
        self.assertContains(response, "Check the highlighted fields")
        self.assertFalse(Task.objects.exists())

    def test_edit_task_preserves_filter_and_displays_date(self):
        task = Task.objects.create(title="Draft", due_date=timezone.localdate())
        url = reverse("tasks:edit", args=[task.pk]) + "?priority=high"
        page = self.client.get(url)
        self.assertContains(page, f'value="{task.due_date.isoformat()}"')

        response = self.client.post(url, {**self.task_data, "title": "Final"}, follow=True)
        self.assertRedirects(response, "/?priority=high")
        self.assertContains(response, "Task updated.")
        task.refresh_from_db()
        self.assertEqual(task.title, "Final")
        self.assertEqual(task.priority, Task.Priority.HIGH)

    def test_status_changes_and_invalid_status(self):
        task = Task.objects.create(title="Review notes")
        url = reverse("tasks:status", args=[task.pk])
        self.assertEqual(self.client.get(url).status_code, 405)

        for status in (Task.Status.IN_PROGRESS, Task.Status.COMPLETED, Task.Status.PENDING):
            with self.subTest(status=status):
                response = self.client.post(url, {"status": status}, follow=True)
                self.assertRedirects(response, self.dashboard)
                self.assertContains(response, "Task status updated.")
                task.refresh_from_db()
                self.assertEqual(task.status, status)

        self.assertEqual(self.client.post(url, {"status": "invalid"}).status_code, 400)
        task.refresh_from_db()
        self.assertEqual(task.status, Task.Status.PENDING)

    def test_delete_requires_post(self):
        task = Task.objects.create(title="Old reminder")
        url = reverse("tasks:delete", args=[task.pk])
        self.assertContains(self.client.get(url), "Old reminder")
        self.assertTrue(Task.objects.filter(pk=task.pk).exists())
        response = self.client.post(url, follow=True)
        self.assertRedirects(response, self.dashboard)
        self.assertContains(response, "Task deleted.")
        self.assertFalse(Task.objects.filter(pk=task.pk).exists())

    def test_search_and_filters_compose_and_counts_stay_global(self):
        match = Task.objects.create(title="Workshop notes", priority=Task.Priority.HIGH)
        Task.objects.create(title="Workshop errands", priority=Task.Priority.LOW)
        Task.objects.create(title="Other notes", priority=Task.Priority.HIGH)
        Task.objects.create(title="Workshop checklist", priority=Task.Priority.HIGH, status=Task.Status.COMPLETED)

        response = self.client.get(self.dashboard, {"q": "WORKSHOP", "status": "pending", "priority": "high"})
        self.assertEqual(list(response.context["tasks"]), [match])
        self.assertEqual(response.context["counts"], {
            "total": 4, "completed": 1, "pending": 3, "in_progress": 0,
        })
        self.assertContains(response, "25%")

    def test_sort_by_creation_or_due_date(self):
        today = timezone.localdate()
        first = Task.objects.create(title="First", due_date=today + timedelta(days=5))
        second = Task.objects.create(title="Second", due_date=today)
        undated = Task.objects.create(title="Undated")
        for sort, expected in (
            ("newest", [undated, second, first]),
            ("oldest", [first, second, undated]),
            ("due", [second, first, undated]),
        ):
            with self.subTest(sort=sort):
                response = self.client.get(self.dashboard, {"sort": sort})
                self.assertEqual(list(response.context["tasks"]), expected)

    def test_only_past_due_unfinished_tasks_show_as_overdue(self):
        today = timezone.localdate()
        yesterday = today - timedelta(days=1)
        Task.objects.create(title="Late", due_date=yesterday, status=Task.Status.IN_PROGRESS)
        Task.objects.create(title="Due today", due_date=today)
        Task.objects.create(title="Finished", due_date=yesterday, status=Task.Status.COMPLETED)
        self.assertContains(self.client.get(self.dashboard), 'class="badge overdue"', count=1)

    def test_post_requires_csrf_token(self):
        client = Client(enforce_csrf_checks=True)
        response = client.post(self.create, self.task_data)
        self.assertEqual(response.status_code, 403)
        self.assertFalse(Task.objects.exists())


class TaskMigrationTests(TransactionTestCase):
    def test_existing_tasks_keep_their_completion_state(self):
        before = [("tasks", "0001_initial")]
        after = [("tasks", "0002_task_details")]
        executor = MigrationExecutor(connection)
        self.addCleanup(lambda: MigrationExecutor(connection).migrate(after))
        executor.migrate(before)
        old_task = executor.loader.project_state(before).apps.get_model("tasks", "Task")
        pending = old_task.objects.create(title="Open task")
        completed = old_task.objects.create(title="Finished task", completed=True)

        MigrationExecutor(connection).migrate(after)
        self.assertEqual(Task.objects.get(pk=pending.pk).status, Task.Status.PENDING)
        finished = Task.objects.get(pk=completed.pk)
        self.assertEqual(finished.status, Task.Status.COMPLETED)
        self.assertEqual(finished.title, "Finished task")
        self.assertEqual(finished.priority, Task.Priority.MEDIUM)
        self.assertIsNotNone(finished.created_at)
