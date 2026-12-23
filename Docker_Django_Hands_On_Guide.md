# Docker Workshop — Deploy a Django Application

**Instructor:** Guerroudji Djamel Eddin Yasser  
**Level:** Beginner  
**Duration:** Approximately 2 hours (including Docker fundamentals)  
**Project:** Django Todo List (Django, HTML, CSS and SQLite)

## Learning objectives

By the end of this lab, you should be able to:

- Create a Dockerfile for an existing application.
- Build and tag a Docker image.
- Run a container and publish a port.
- Inspect, stop, start and remove a container.
- Persist SQLite data using a named Docker volume.
- Rebuild and redeploy an updated application.

> **Scope:** This is a local learning exercise. We use Django's development server, not a production web server. Do not expose this application to the public internet.

## Prerequisites

- Docker Engine or Docker Desktop, running.
- Python 3.12 and pip for the initial local demonstration (optional if you only run Docker).
- An editor such as VS Code and a terminal.
- The ready-made Django Todo List starter project provided by the instructor.
- Internet access to download the base image and Python dependencies.

The examples use Bash (Linux, macOS or WSL on Windows). Docker commands are written on one line where possible so they can also be run in PowerShell.

---

## 1. Verify your Docker installation (5 minutes)

Open a terminal and run:

```bash
docker version
docker run hello-world
```

**Expected result:** The terminal displays a message containing "Hello from Docker!".

If Docker reports that it cannot connect to the Docker daemon, start Docker Desktop or the Docker Engine service before continuing.

- [ ] Docker can run a container.

## 2. Explore and run the project locally (10 minutes)

Open the provided Django project in your editor. Enter the directory that contains `manage.py` and `requirements.txt`.

```bash
cd django-todo
```

Replace `django-todo` with the actual directory name if it differs.

The project should have a structure similar to this:

```text
django-todo/
├── manage.py
├── requirements.txt
├── config/             # Django project settings (name may differ)
├── tasks/              # Django application
│   ├── migrations/
│   ├── templates/
│   └── static/
└── data/               # SQLite directory
```

The database configuration in Django's `settings.py` should point to the dedicated data directory:

```python
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": BASE_DIR / "data" / "db.sqlite3",
    }
}
```

For the local workshop, keep `DEBUG = True` and ensure your development `ALLOWED_HOSTS` permits `localhost` and `127.0.0.1`.

Create a virtual environment and start the app:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
mkdir -p data
python manage.py migrate
python manage.py runserver
```

On Windows PowerShell, use `py -3.12 -m venv .venv`, then `.\.venv\Scripts\Activate.ps1` instead of the first two Bash commands. Create `data` if it does not exist, then run the remaining Python commands.

Open [http://localhost:8000](http://localhost:8000).

**Exercise:** Create a task, mark it complete and verify that the interface works.

Stop the local server with **Ctrl+C** before the Docker exercise, to free port 8000.

- [ ] The Django app runs locally (or you have watched the instructor's demonstration).

## 3. Create a Dockerfile (15 minutes)

At the root of the project, next to `manage.py`, create a file named **Dockerfile** (no extension).

```dockerfile
FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

COPY . .

RUN mkdir -p data

EXPOSE 8000

CMD python manage.py migrate && \
    exec python manage.py runserver 0.0.0.0:8000 --noreload
```

| Instruction | Purpose |
| --- | --- |
| `FROM` | Selects the Python base image. |
| `WORKDIR` | Sets the working directory inside the image. |
| `COPY` | Copies files from the project into the image. |
| `RUN` | Executes commands at image build time. |
| `EXPOSE` | Documents the port used by the application. |
| `CMD` | Sets the command executed when the container starts. |

The last command applies the existing Django migrations and starts the server. Listening on `0.0.0.0:8000` inside the container allows the Docker host's published port to reach Django. The `exec` command makes the server replace the startup shell.

**Think:** What is the difference between `RUN` and `CMD`?

- [ ] The Dockerfile is saved at the project root.

## 4. Create a .dockerignore file (5 minutes)

Create **.dockerignore** in the same directory:

```text
.venv/
venv/
**/__pycache__/
**/*.pyc
.git/
.env
data/
*.sqlite3
```

This keeps local dependencies, caches, environment files and the local database out of the image. The Dockerfile recreates the empty data directory. Do not exclude Django migrations, templates or static files.

- [ ] The .dockerignore file is saved.

## 5. Build your Docker image (10 minutes)

Run this from the directory containing the Dockerfile:

```bash
docker build -t django-todo:1.0 .
```

- `build`: creates an image using the Dockerfile.
- `-t django-todo:1.0`: assigns a name and version tag.
- `.`: uses the current folder as the build context.

List the available images:

```bash
docker images
```

**Expected result:** An image with repository `django-todo` and tag `1.0` appears. The first build may take longer because Docker downloads dependencies.

- [ ] My image appears in the image list.

## 6. Run your Django container (10 minutes)

```bash
docker run -d --name todo -p 127.0.0.1:8000:8000 django-todo:1.0
```

| Option | Purpose |
| --- | --- |
| `-d` | Runs the container in the background. |
| `--name todo` | Gives the container a name. |
| `-p 127.0.0.1:8000:8000` | Maps local host port 8000 to container port 8000, limiting access to the host. |
| `django-todo:1.0` | Specifies the image to run. |

```bash
docker ps
docker logs todo
```

Wait until migrations complete and the server starts. Open [http://localhost:8000](http://localhost:8000).

**Exercise:** Create a test task called `Temporary task`.

> This first container has no volume. Its test data is intentionally disposable.

- [ ] The app works inside Docker.

## 7. Manage and inspect the container (10 minutes)

Run the following commands:

```bash
docker ps -a
docker logs todo
docker stop todo
docker start todo
```

Refresh the browser after restarting the server. The temporary task should still exist because you restarted the same container.

Open a shell inside the running container:

```bash
docker exec -it todo sh
```

Inside the container, inspect its files:

```bash
pwd
ls -la
ls -la /app/data
exit
```

**Think:** Where is the SQLite database stored? What happens if you remove the container rather than simply stopping it?

- [ ] I can inspect, stop and restart a container.

## 8. Persist SQLite data with a Docker volume (15 minutes)

Remove the initial test container.

> **Warning:** This removes the temporary tasks stored inside that container. It does not delete the SQLite database from your original local source project.

```bash
docker stop todo
docker rm todo
```

Create a named volume:

```bash
docker volume create todo-data
docker volume ls
```

Start a new container with this volume:

```bash
docker run -d --name todo -p 127.0.0.1:8000:8000 -v todo-data:/app/data django-todo:1.0
```

The option `-v todo-data:/app/data` mounts the named volume at the directory used by SQLite.

```text
Browser: localhost:8000
         |
         v
Container: todo (Django, port 8000)
         |
         v
Named volume: todo-data
         └── db.sqlite3
```

Open the application after it starts and create a new task named **Learn Docker**.

### Test persistence

Remove the container again and create a new one with the **same volume**.

```bash
docker stop todo
docker rm todo
docker run -d --name todo -p 127.0.0.1:8000:8000 -v todo-data:/app/data django-todo:1.0
```

Refresh [http://localhost:8000](http://localhost:8000).

**Expected result:** The task "Learn Docker" is still present.

- [ ] My task survived container removal and recreation.

## 9. Update and redeploy the app (15 minutes)

Change something visible in your original source code, for example:

- The dashboard heading.
- The main button color.
- The page background.

Save your changes. Build a new version of the image:

```bash
docker build -t django-todo:1.1 .
docker images
```

Replace the old container while keeping the named volume:

```bash
docker stop todo
docker rm todo
docker run -d --name todo -p 127.0.0.1:8000:8000 -v todo-data:/app/data django-todo:1.1
```

Refresh the browser (hard refresh if needed).

**Expected result:** The visual update is present, and "Learn Docker" is still saved.

- [ ] I deployed a new image version without losing data.

---

## Troubleshooting

| Problem | What to do |
| --- | --- |
| Docker daemon unavailable | Start Docker Desktop or Docker Engine. |
| Build cannot find Dockerfile | Run `ls` (or `dir`) and enter the project root. |
| Build fails during pip installation | Check internet access, Python compatibility and `requirements.txt`. |
| Port 8000 already in use | Stop the local Django server, or use `-p 127.0.0.1:8080:8000` and visit localhost:8080. |
| Container name already exists | Use `docker ps -a`; stop and remove only the old workshop container if appropriate. |
| Browser cannot connect | Run `docker ps -a` and `docker logs todo`; confirm the server is running. |
| Django returns HTTP 400 | Check that localhost and 127.0.0.1 are allowed in the development settings. |
| SQLite cannot open database | Check that the data directory exists and is writable and confirm the SQLite path. |
| Tasks disappear | Check that the same volume is mounted at `/app/data`. Inspect the database setting and run `docker volume ls`. |

## 10. Clean up the lab (5 minutes)

Stop and remove the application container:

```bash
docker stop todo
docker rm todo
docker volume ls
```

You can keep the `todo-data` volume to run the application again later.

**Optional — only if you want to permanently delete the workshop database and its tasks:**

```bash
docker volume rm todo-data
```

---

## Final challenge

Without copying the run command from above, create a new container named `todo-challenge` that:

1. Uses the image `django-todo:1.1`.
2. Publishes the application on localhost port **8080**.
3. Mounts the existing `todo-data` volume at `/app/data`.
4. Runs in the background.
5. Shows your existing tasks in the browser.

**Hint:** Container-side port remains 8000. Stop any other container using the same SQLite volume before starting the challenge.

Clean up your challenge container after finishing. If you already deleted `todo-data`, recreate it first; the original tasks will no longer be available.

## Review questions

- What is the difference between a Docker image and a container?
- Why do we use a Dockerfile and a .dockerignore file?
- What is the difference between a host port and a container port?
- Why does `docker stop` preserve data but removing an unmounted container can erase it?
- Why do we rebuild the image after changing source code?
- Why is a named volume useful for SQLite?

## Official documentation

- [Dockerfile overview](https://docs.docker.com/build/concepts/dockerfile/)
- [Docker run reference](https://docs.docker.com/reference/cli/docker/container/run/)
- [Port publishing](https://docs.docker.com/engine/network/port-publishing/)
- [Docker volumes](https://docs.docker.com/engine/storage/volumes/)
- [Django deployment documentation](https://docs.djangoproject.com/en/5.2/howto/deployment/)

**End of workshop.** You have containerized a Django application, deployed it locally and preserved its database across container replacements.
