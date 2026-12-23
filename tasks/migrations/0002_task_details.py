from django.db import migrations, models
from django.utils import timezone


def copy_status(apps, schema_editor):
    tasks = apps.get_model("tasks", "Task").objects.using(schema_editor.connection.alias)
    tasks.filter(completed=True).update(status="completed")


def restore_completed(apps, schema_editor):
    tasks = apps.get_model("tasks", "Task").objects.using(schema_editor.connection.alias)
    tasks.update(completed=False)
    tasks.filter(status="completed").update(completed=True)


class Migration(migrations.Migration):
    dependencies = [("tasks", "0001_initial")]

    operations = [
        migrations.AddField(
            model_name="task", name="description", field=models.TextField(blank=True)
        ),
        migrations.AddField(
            model_name="task",
            name="priority",
            field=models.CharField(
                choices=[("low", "Low"), ("medium", "Medium"), ("high", "High")],
                default="medium",
                max_length=6,
            ),
        ),
        migrations.AddField(
            model_name="task",
            name="status",
            field=models.CharField(
                choices=[
                    ("pending", "Pending"),
                    ("in_progress", "In progress"),
                    ("completed", "Completed"),
                ],
                default="pending",
                max_length=11,
            ),
        ),
        migrations.AddField(
            model_name="task", name="due_date", field=models.DateField(blank=True, null=True)
        ),
        migrations.AddField(
            model_name="task",
            name="created_at",
            field=models.DateTimeField(auto_now_add=True, default=timezone.now),
            preserve_default=False,
        ),
        migrations.RunPython(copy_status, restore_completed),
        migrations.RemoveField(model_name="task", name="completed"),
        migrations.AlterModelOptions(
            name="task", options={"ordering": ["-created_at", "-pk"]}
        ),
    ]
