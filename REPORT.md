# Lab Report: Containerized Web Demo with Docker

**Course:** DSA 502 (Week 12)  
**Author:** [Your name]  
**Date:** April 19, 2026  

---

## 1. Purpose

This project builds a small Python web application, packages it with **Docker**, and runs it as a **container** on the local machine. The goal is to practice the image build workflow, port publishing, and basic ideas of **process isolation** and **repeatable environments** in a way that is easy to demonstrate in class.

---

## 2. Summary of what was built

| Item | Description |
|------|-------------|
| **Application** | `app.py` — a single-file HTTP server using only the **Python standard library** (`http.server`, `json`, `urllib.parse`, etc.). No `pip` dependencies. |
| **Container image** | Defined by `Dockerfile`; base OS is **Debian Bookworm** with **Python 3.11** (slim variant). |
| **Network** | The app listens on **0.0.0.0:8080** inside the container so traffic from the host can reach it when port **8080** is published. |

The user interface is a simple **HTML** landing page at `/` with in-page notes for a live demo. Several **JSON** endpoints support checks and discussion of runtime behavior.

---

## 3. Technical design

### 3.1 Dockerfile

The image is built in three logical layers:

1. **Base image:** `public.ecr.aws/docker/library/python:3.11-slim-bookworm`  
   This is the **Docker Official Images** Python image, pulled from **AWS Public ECR** instead of Docker Hub’s default CDN. The Bookworm-based slim image keeps the footprint small while staying on a stable Debian release.

2. **Application files:** `WORKDIR /app` and `COPY app.py .` place the program in the container filesystem.

3. **Runtime:** `EXPOSE 8080` documents the port; `CMD ["python", "app.py"]` starts the server when a container starts.

### 3.2 Application routes

| Route | Role |
|-------|------|
| `GET /` | HTML demo page (talking points, links, hostname summary). |
| `GET /health` | JSON liveness check: `{"status":"ok"}`. |
| `GET /api/info` | JSON with hostname, PID, Python version, platform string, and whether `/.dockerenv` exists. |
| `GET /api/stats` | JSON with a **request counter** since the process started (resets when the container exits). |
| `GET /api/echo?msg=...` | JSON echo of a query parameter. |
| Other paths | `404` JSON with `error` and `path`. |

The server binds to **`0.0.0.0`**, not only `127.0.0.1`, which is required so **Docker port mapping** from the host into the container works as expected.

---

## 4. How to build and run

Commands below assume PowerShell and that **Docker Desktop** is running.

```powershell
Set-Location C:\DSA502Week12\simple-docker-app
docker build -t simple-docker-app .
docker run --rm -p 8080:8080 simple-docker-app
```

Then open a browser to **http://localhost:8080** (and try `/api/info`, `/health`, etc.).

- **`docker build -t simple-docker-app .`** reads the `Dockerfile` in the current directory and creates a local image tagged `simple-docker-app`.  
- **`docker run --rm -p 8080:8080 simple-docker-app`** starts a **container** from that image, maps **host TCP 8080** to **container TCP 8080**, and removes the container filesystem when the process stops (`--rm`).

---

## 5. Docker concepts demonstrated

1. **Image vs container** — The **image** is the saved template (layers + metadata). A **container** is a running (or stopped) instance with its own writable layer and process namespace.

2. **Port publishing** — `-p 8080:8080` connects the host’s port to the container’s listening port so the app is reachable from the browser without being inside the container shell.

3. **Isolation** — Each new `docker run` typically gets a **new hostname** and **new PID** for the Python process, visible in `/api/info`, which helps explain that containers are separate environments.

4. **Reproducibility** — The same `Dockerfile` can be shared; anyone with Docker can rebuild a consistent runtime (subject to base image updates).

---

## 6. Problems encountered and how they were addressed

| Problem | Cause | Resolution |
|---------|--------|------------|
| TLS error when pulling the base image (`x509: certificate has expired or is not yet valid` on a Cloudflare R2 URL) | Host or Docker environment had **TLS or time** issues reaching Docker Hub’s CDN, or network interception. | Switched `FROM` to **AWS Public ECR** mirror of the same official image so pulls use a different endpoint and certificate chain. Also verify **correct system time** and corporate **proxy / SSL inspection** settings. |
| PowerShell error: `'from' keyword is not supported` | Dockerfile line `FROM ...` was pasted into the **shell**; Dockerfiles are not executed by PowerShell. | Run **`docker build`** so Docker reads `FROM` from the `Dockerfile`. |
| `Bind for 0.0.0.0:8080 failed: port is already allocated` | A **previous container** (or another program) was still bound to host port **8080**. | Run `docker ps`, then `docker stop <id>` for the old container, **or** use another host port, e.g. `-p 8081:8080` and browse **http://localhost:8081**. |

---

## 7. Suggested evidence for submission

If the instructor asks for artifacts, you can attach:

1. Screenshot of **`docker build`** completing successfully.  
2. Screenshot of **`docker ps`** while the app is running (shows port mapping).  
3. Screenshot of the browser on **`/`** and one JSON page (e.g. **`/api/info`**).  
4. This report as a **PDF** (export from Word or “Print to PDF” from a Markdown preview).

---

## 8. Conclusion

This exercise showed how to **containerize** a minimal Python web service with a short `Dockerfile`, how **host port mapping** exposes the service for demos, and how runtime details (**hostname**, **PID**, **`/.dockerenv`**) help explain **isolation** in class. Dealing with **TLS**, **shell vs Dockerfile syntax**, and **port conflicts** also reflects realistic day-to-day issues when adopting Docker on a laptop or lab machine.

---

## 9. References

- Docker documentation: [https://docs.docker.com/](https://docs.docker.com/) — *Get started*, *Dockerfile reference*, *docker build*, *docker run*.  
- AWS Public ECR gallery (Docker Hub mirror): [https://gallery.ecr.aws/](https://gallery.ecr.aws/) — search for `docker/library/python`.  
- Python `http.server` module: [https://docs.python.org/3/library/http.server.html](https://docs.python.org/3/library/http.server.html).
