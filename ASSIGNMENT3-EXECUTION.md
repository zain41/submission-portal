# CSC418 Assignment 3 — Execution Record

Student environment: `SP23-BCS-015`

Date checked: 15 December 2026

This record describes work verified in the `submission_portal` project and its local Docker environment. Jenkins builds and GitHub pushes are explicitly distinguished from local test runs.

## Results by assignment task

| Task | Result | Evidence |
| --- | --- | --- |
| 1. Run the portal | Verified locally. The portal opened and its three provided tests passed. | `evidence/screenshots/task1-portal.png`, `evidence/logs/corrected-run.txt` |
| 2. GitHub project | Existing Git repository and remote found. Jenkins documentation and pipeline files are prepared locally; the changes are not committed or pushed. | `README.md`, `git status` in the repository |
| 3. Controller and Agent | Separate containers are running with resource limits and separate persistent volumes. Built-in executors are zero. The Agent node is connected with one executor and Python/curl installed. | `evidence/logs/docker-architecture.txt`, `docker-limits-volumes.txt`, `jenkins-agent-online.txt` |
| 4. Pipeline | Jenkinsfile implements the requested stages and failure-reporting flow. It has not run in Jenkins because it is not yet on GitHub and no Pipeline job exists yet. | `Jenkinsfile`, `build_report.py` |
| 5. Workflow demonstration | Container separation, limits, volumes, zero Controller executors, connected Agent, resource monitoring, and host receiver reachability from the Agent were checked. Queueing, Jenkins artifacts/build history, and Agent reconnection during a queued build remain unverified because the Pipeline job does not exist yet. | `evidence/logs/` and `test-report.json` |
| 6. Pass/fail/corrected demonstration | Verified locally with real pytest runs and JSON generation. No Jenkins or GitHub failure/correction builds were run. | `evidence/logs/intentional-failure.txt`, `corrected-run.txt`, `demo-failing-report.json`, `corrected-report.txt` |

## Task 1 — Portal and tests

The existing Flask portal was run at `http://127.0.0.1:5000`. The browser screenshot is `evidence/screenshots/task1-portal.png`. Tests use the actual `test_app.py` and the project's virtual environment.

The unchanged application passed all three provided tests:

```text
test_valid_submission       PASSED
test_missing_registration_number PASSED
test_invalid_url            PASSED
3 passed
```

The test output is in `evidence/logs/corrected-run.txt`. JUnit output is in `junit.xml`.

## Task 2 — GitHub project

The local `origin` remote is `https://github.com/zain41/submission-portal.git`, branch `main`. The working tree now contains the Jenkins pipeline, agent Dockerfile, JSON report generator, updated host receiver, and Jenkins-specific README. They remain local and uncommitted, so the public remote does not yet contain this assignment work.

## Task 3 — Docker Controller and Agent

Docker Desktop is running. The containers are:

- `sp23-bcs-015-jenkins-controller`, Jenkins LTS, 2 CPUs / 2 GiB, persistent Jenkins home.
- `sp23-bcs-015-jenkins-agent`, custom SSH Agent image with Python 3.13, venv support, pip, and curl; 1 CPU / 1 GiB, separate persistent workspace.
- Docker network: `submission_portal_sp23-bcs-015-net`.

Jenkins Controller configuration reports `<numExecutors>0</numExecutors>`. The node `sp23-bcs-015-linux` is saved with one executor, exclusive label, and workspace `/home/jenkins/agent`. A dedicated Ed25519 SSH credential is stored in Jenkins and the Agent is connected and online. The Controller's job folder is empty.

The current memory/CPU sample and container mounts/limits are recorded under `evidence/logs/`.

## Task 4 — Pipeline and JSON report

`Jenkinsfile` targets `sp23-bcs-015-linux`, polls SCM, checks out source, prints job/build/agent details, installs Python dependencies, runs pytest into JUnit XML, and catches test failures so report generation and delivery can continue. It archives `junit.xml` and `report.json` and posts the report to `http://host.docker.internal:5001/report`.

`build_report.py` derives the total, passed, failed, and skipped counts from actual JUnit results and includes any failing test names. The host receiver listens on `0.0.0.0:5001`, saves the latest report to `test-report.json`, and keeps per-build files in `reports/`.

The receiver accepted both a host POST and a POST made from the Agent container to `host.docker.internal`. The final `test-report.json` is the corrected passing report (`3 passed, 0 failed`).

## Task 5 — Workflow and architecture evidence

The Controller and Agent were confirmed as separate running containers. Resource limits, persistent volumes, zero Controller executors, Agent Python availability, and Docker resource usage are recorded in:

- `evidence/logs/docker-architecture.txt`
- `evidence/logs/docker-limits-volumes.txt`
- `evidence/logs/docker-stats.txt`
- `evidence/logs/jenkins-current-state.txt`

The Agent is connected, but there is no Pipeline job to queue and Jenkins has no build history or archived artifacts for this assignment yet. Those demonstrations must follow after the Jenkinsfile is pushed and the Pipeline job is created.

## Task 6 — Passing, failing, corrected results

The failure was created in an isolated temporary copy under `C:\temp\a3-failing-demo`; the working application was not damaged. The defect made `is_valid_url()` accept every string. The actual pytest run reported `2 passed, 1 failed`, with `test_invalid_url` failing. `build_report.py` created a failed JSON report, and the receiver saved it as `reports/demo-failing-failed.json`.

The unmodified project was then run again and reported `3 passed, 0 failed`. Its passed report was sent through the host receiver and from the Agent container. Logs and JSON are retained in `evidence/logs/` and `reports/`.

These are local verification runs; they are not Jenkins build numbers and do not substitute for the assignment's required GitHub-triggered Jenkins pass/fail/correction sequence.

## Remaining steps for the full Jenkins demonstration

1. Push the prepared project files to the GitHub `main` branch, then create Pipeline job `sp23-bcs-015-assignment-pipeline` from SCM using `Jenkinsfile`.
3. Run and capture a Jenkins passing build, an intentionally failing pushed revision with a received report, and a corrected passing revision.
4. Capture Jenkins artifacts/build history, Agent-offline queue, Agent restart/dequeue, and `docker stats` screenshots.

Jenkins is available at `http://localhost:8080`. Its existing admin account is protected by Jenkins authentication; no username/password or active browser session was available in the workspace. The local changes are ready for review, but the external GitHub push has not been made.
