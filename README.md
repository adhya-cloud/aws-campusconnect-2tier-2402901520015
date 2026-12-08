# CampusConnect - Project 2

A student directory on Amazon EC2, with a private Amazon RDS database, shared Amazon EFS photo storage, and a one-time AWS DMS migration of 20 legacy records.

**Level:** Intermediate · **Guide estimate:** 12-15 hours  
**GitHub repo name:** `aws-campusconnect-2tier-2402901520015`  
**Status:** App and deployment scripts are prepared. AWS account setup and resource creation are not performed from this folder.

## App preview

CampusConnect provides student search, a directory, profile photo upload, and `/health` status for the DB and EFS mount. Uploaded photos are stored under `/mnt/efs/photos`; the EC2 startup script mounts EFS there. The app creates its MySQL table on the first request, so the target table is present before DMS loads records.

## Run locally

Requirements: Docker Desktop with Docker Compose.

```powershell
docker compose up --build
```

Open [http://localhost:8080](http://localhost:8080). Check [http://localhost:8080/health](http://localhost:8080/health). Photos are stored in `shared/photos/`; the local MySQL data persists in the Compose volume. To stop, run `docker compose down`. To remove local DB data too, run `docker compose down -v`.

The local Compose credentials are for local development only. They are not AWS credentials and must never be reused for a deployed database.

## Before using AWS

1. Choose an AWS region and use the same region for all resources. Confirm account permissions and check the AWS Pricing Calculator for EC2, RDS, EFS, DMS, NAT/network transfer, snapshots, CloudWatch Logs, and alarms. The guide's 12-15 hour estimate is not a price estimate.
2. Replace `2402901520015` in the repository name and resource names with your own roll number. Put your name and roll number in the README only where the template requests them.
3. Create a **public** GitHub repository on branch `main`. Upload `app/` and `scripts/` plus `README.md` and `docs/`. Do not upload a completed user-data script, passwords, endpoints, key pairs, or private IPs. Keep the repository public only for this learning exercise and remove it or make it private afterward if it contains personal details.
4. Keep real credentials on paper as the supplied guide requests. Use letters and numbers only for this exercise's passwords. Never commit real credentials to GitHub or screenshots.
5. Read `docs/aws-runbook.md` before launching anything. The runbook follows the supplied PDF sequence and includes the cleanup order.

## Files

| Path | Purpose |
|---|---|
| `app/` | Flask directory app and browser UI |
| `scripts/web-user-data.sh` | EC2 bootstrap: EFS mount, app setup, nginx and systemd |
| `scripts/legacy-mariadb-user-data.sh` | Temporary source database with 20 sample records for DMS |
| `scripts/migrate-local.py` | Optional local CSV-to-MySQL import |
| `legacy_students.csv` | Same 20 synthetic sample records |
| `docs/aws-runbook.md` | AWS resource build, migration, backups, monitoring and cleanup steps |
| `docs/cost-estimate.md` | Cost items and stopping/deletion checklist |
| `docs/architecture.svg` | Editable architecture sketch for the project report |
| `screenshots/` | Empty folder for your own evidence screenshots |

## Personal details to fill in yourself

The guide asks for a GitHub username, roll number, and name. They were not supplied here, so the launch script contains clear replacement markers. Before launch, edit the **local copy** of `scripts/web-user-data.sh` in the EC2 user-data box. Do not save or commit the filled copy. The legacy DB password also belongs in the EC2 user-data box for that temporary instance.

## What I did / what I learned

Fill this section after you complete the AWS runbook. Add one sentence per AWS service and attach your own screenshots from the checklist in `docs/aws-runbook.md`.

## Screenshots

Add the evidence files listed in the runbook. Avoid showing passwords, account IDs, email addresses, or other personal information.

## Cleanup

Use the exact deletion order in `docs/aws-runbook.md`. DMS, RDS, EFS, EC2, snapshots, log groups, and networking resources can continue to incur charges while they exist.
