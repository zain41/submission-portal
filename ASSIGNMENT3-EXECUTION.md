# CSC418 Assignment 3 — Execution Record

Student environment: `SP23-BCS-015`  
Date: 15 December 2026

This document records the completed portal, Docker, GitHub, and Jenkins practical. Task 1 includes a browser screenshot; command output and Jenkins build logs document the remaining operational steps.

## Results

| Task | Result | Evidence |
| --- | --- | --- |
| 1. Run portal and tests | Flask portal opened locally; all 3 provided tests passed. | `evidence/screenshots/task1-portal.png`, `evidence/logs/corrected-run.txt` |
| 2. GitHub project | Assignment files committed and pushed to `main`. | [GitHub repository](https://github.com/zain41/submission-portal), commits below |
| 3. Controller and Agent | Separate limited containers, persistent volumes, Controller with zero executors, connected one-executor Agent. | `evidence/logs/docker-architecture.txt`, `docker-limits-volumes.txt`, `jenkins-agent-online.txt` |
| 4. Pipeline/report | Jenkins pipeline ran on the labeled Agent; JUnit and JSON reports were archived and posted to the host receiver. | `Jenkinsfile`, `build_report.py`, Jenkins logs below |
| 5. Workflow demonstration | SCM polling, offline Agent queue, restart/dequeue, artifact retention, and resource use were observed. | `jenkins-queue-agent-offline.txt`, Jenkins build logs, `docker-stats.txt` |
| 6. Pass/fail/recovery | Jenkins #1 passed, #2 failed on the intentional URL-validation defect, #3 passed after correction, and #4 passed after queued Agent recovery. | `jenkins-build-1.log`, `jenkins-build-2.log`, build 3/4 records and receiver reports |

## GitHub revisions and Jenkins results

Repository: <https://github.com/zain41/submission-portal> (branch `main`).

| Jenkins build | Revision | Result | Test result |
| --- | --- | --- | --- |
| #1 | `29ddba2` | SUCCESS | 3 passed, 0 failed |
| #2 | `7832fe3` | FAILURE | Intentional defect: 2 passed, 1 failed (`test_invalid_url`) |
| #3 | `af7542b` | SUCCESS | Correction: 3 passed, 0 failed |
| #4 | `df783dc` | SUCCESS | Queued while Agent offline, resumed after Agent restart; 3 passed, 0 failed |

Jenkins SCM polling detected each pushed revision. Build #2 still generated, archived, and delivered its failure report. The receiver retains per-build JSON in `reports/`; Jenkins retains `junit.xml` and `report.json` artifacts per build. Build #4 archived both artifacts and delivered the report successfully.

## Docker and queue demonstration

The Controller container is `sp23-bcs-015-jenkins-controller` (2 CPUs, 2 GiB memory) and the Agent is `sp23-bcs-015-jenkins-agent` (1 CPU, 1 GiB). Each has its own persistent volume. The Controller has zero built-in executors. Agent node `sp23-bcs-015-linux` has one executor and runs Python, pip, venv, and curl. SSH key authentication is configured over the private Docker network.

For build #4, the Agent was stopped while Jenkins remained running. The SCM poll scheduled the build; its log recorded “Still waiting to schedule task” and that the Agent was offline. After the Agent restarted, Jenkins assigned the queued build and it completed successfully. See `evidence/logs/jenkins-queue-agent-offline.txt` and the Jenkins #4 log.

Container limits, volumes, online state, and a `docker stats` sample are saved in `evidence/logs/`. The host receiver listens on port 5001 and the Agent delivered reports through `host.docker.internal`.

## Local portal and isolated failure check

The portal was run at `http://127.0.0.1:5000`; screenshot: `evidence/screenshots/task1-portal.png`. The provided test suite passed all three tests. The intentional defect was confined to a temporary copy so it did not damage the final application. Both the isolated local failure and the real Jenkins failure are documented in `evidence/logs/intentional-failure.txt` and the Jenkins #2 log.

## Evidence and reproduction

See `README.md` for setup and run instructions. The Jenkinsfile polls `main`, installs requirements in the Agent virtual environment, runs pytest, parses JUnit results into JSON, archives both reports, and posts JSON to the host receiver. Jenkins is available at `http://localhost:8080` while the local Docker environment is running.
