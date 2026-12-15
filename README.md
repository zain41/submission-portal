# Assignment Submission Portal — Jenkins CI

CSC418 DevOps for Cloud Computing, Assignment 3. This repository contains the provided Flask portal, its pytest checks, a Jenkins Controller–Agent pipeline, a JSON report generator, and a host-side report receiver.

GitHub repository: <https://github.com/zain41/submission-portal>

## Components and naming

All Jenkins and Docker resources use the registration prefix `sp23-bcs-015`:

| Component | Name |
| --- | --- |
| Controller container | `sp23-bcs-015-jenkins-controller` |
| Agent container | `sp23-bcs-015-jenkins-agent` |
| Agent node and label | `sp23-bcs-015-linux` |
| Jenkins job | `sp23-bcs-015-assignment-pipeline` |
| Docker network | `submission_portal_sp23-bcs-015-net` |
| Controller volume | `submission_portal_sp23-bcs-015-jenkins-home` |
| Agent workspace volume | `submission_portal_sp23-bcs-015-agent-workspace` |

The Controller uses two CPUs and 2 GiB of memory. The Agent uses one CPU and 1 GiB. The Controller stores Jenkins configuration and build history in its own persistent volume; the Agent has a separate workspace volume. The Controller has zero built-in executors, and the Agent has one executor.

The Agent's SSH port is exposed only to the private Docker network. The Windows bind mount for `authorized_keys` reports permissive Unix mode bits, so the Agent image sets `StrictModes no`; SSH public-key authentication remains required.

## Run the portal and tests on Windows

From PowerShell in the repository directory:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python app.py
```

Open `http://127.0.0.1:5000`. The portal accepts name, registration number, assignment title, and an HTTP(S) submission URL. Run the automated tests in another terminal:

```powershell
.\.venv\Scripts\Activate.ps1
pytest -v
```

## Start the host report receiver

Start this outside Docker before running a Jenkins build:

```powershell
.\.venv\Scripts\python.exe receiver.py
```

It listens on `0.0.0.0:5001` and accepts `POST /report`. The Agent posts to `http://host.docker.internal:5001/report`. The latest report is written to `test-report.json`; each build is also retained as `reports/<build>-<status>.json`.

## Start Jenkins with Docker Compose

Docker Desktop must be running. From the repository directory:

```powershell
docker compose up -d --build
docker compose ps
```

Open `http://localhost:8080`. Configure the built-in node with zero executors. Configure a permanent SSH agent named and labeled `sp23-bcs-015-linux`, with one executor and remote root `/home/jenkins/agent`. Use the mounted key pair in `sp23-bcs-015-agent-keys` for the SSH credential, host `sp23-bcs-015-jenkins-agent`, port 22, and known-host verification. The agent image installs Python, pip, venv support, and curl for the pipeline.

Create a Pipeline job named `sp23-bcs-015-assignment-pipeline`, select “Pipeline script from SCM”, set Git to this repository's GitHub URL and branch `*/main`, and use `Jenkinsfile` as the script path. The Jenkinsfile polls SCM every two minutes. A push to the configured branch triggers the next poll.

To stop or restart only the Agent while keeping the Controller up:

```powershell
docker stop sp23-bcs-015-jenkins-agent
docker start sp23-bcs-015-jenkins-agent
```

Trigger a build while the Agent is stopped to observe the queue; restarting it lets Jenkins assign the queued work. Monitor resource use with:

```powershell
docker stats --no-stream sp23-bcs-015-jenkins-controller sp23-bcs-015-jenkins-agent
```

## Pipeline stages and evidence

The `Jenkinsfile` checks out the triggering revision, prints job/build/agent details, installs requirements in an agent-side virtual environment, and runs pytest with JUnit XML output. `catchError` records test failures while allowing report generation, artifact archiving, and report delivery to continue. `build_report.py` derives passed, failed, and skipped counts and failing test names from the actual JUnit results. Jenkins archives both `junit.xml` and `report.json`; the receiver stores the received JSON locally.

For the required failure and recovery demonstration, first run the unchanged application and record the passing build. Then introduce a temporary defect in URL validation, push it to the configured branch, and verify that tests fail while the report is still received and archived. Revert the defect, push the correction, and verify the next build passes. Keep screenshots of the Controller/Agent configuration, build stages, archived artifacts, received reports, Agent-offline queue, Agent reconnection, and `docker stats` output in the submission evidence folder.

## Local report generation

After running tests with JUnit output, the report can also be created manually:

```powershell
pytest -v --junitxml=junit.xml
python build_report.py junit.xml report.json
```

See [ASSIGNMENT3-EXECUTION.md](ASSIGNMENT3-EXECUTION.md) and `evidence/` for the recorded practical results.
