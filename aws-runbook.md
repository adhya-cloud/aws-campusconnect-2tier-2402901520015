# Project 2 AWS runbook

This checklist follows the supplied **AWS Projects - Simple Guide** PDF (Project 2, Parts 1-9). Use a single region throughout. Replace `2402901520015` with your own roll number. Resource creation is manual; this package does not have access to your AWS account.

## Part 1 - Public GitHub repository

Create `aws-campusconnect-2tier-2402901520015` as a public repo on branch `main`. Upload the contents of this folder, especially `app/` and `scripts/`. Keep passwords, real endpoints, private IPs, `.pem` keys, filled user-data and account IDs out of the repo. Commit small clear steps as you work. Screenshot: `p2-01-vpc-resource-map.png` is used later for the VPC map.

## Part 2 - VPC and subnets

1. Create VPC `campusconnect-vpc-2402901520015` with IPv4 CIDR `10.0.0.0/16`; enable DNS hostnames.
2. Create four subnets, each in a different availability zone where possible:

   | Name | CIDR | Route |
   |---|---|---|
   | `cc-public-a-2402901520015` | `10.0.1.0/24` | Internet gateway |
   | `cc-public-b-2402901520015` | `10.0.2.0/24` | Internet gateway |
   | `cc-private-a-2402901520015` | `10.0.11.0/24` | Private |
   | `cc-private-b-2402901520015` | `10.0.12.0/24` | Private |

3. Enable auto-assign public IPv4 on both public subnets. Create and attach one internet gateway. Create a public route table with `0.0.0.0/0` to that gateway and associate both public subnets. Create a private route table and associate both private subnets. This learning topology has no NAT gateway; private DB and EFS do not need public IPs.
4. Capture the VPC resource map as `screenshots/p2-01-vpc-resource-map.png`.

## Part 3 - Security groups and EC2 role

Create all security groups in the project VPC:

| Group | Inbound rule |
|---|---|
| `cc-web-sg-2402901520015` | HTTP TCP 80 from `0.0.0.0/0` (learning demo) |
| `cc-dms-sg-2402901520015` | None initially |
| `cc-efs-sg-2402901520015` | NFS TCP 2049, source `cc-web-sg-2402901520015` |
| `cc-legacy-sg-2402901520015` | MySQL/Aurora TCP 3306, source `cc-dms-sg-2402901520015` |
| `cc-db-sg-2402901520015` | MySQL/Aurora TCP 3306, sources `cc-web-sg-2402901520015` and `cc-dms-sg-2402901520015` |

Keep default outbound access for this learning exercise. In the VPC network ACL, the guide has inbound TCP 3306, TCP 2049 and TCP 1024-65535 from `10.0.0.0/16`, plus outbound TCP 0-65535; add these only if your NACL is restrictive. Security groups remain the primary control. Screenshot: `p2-02-db-sg-rules.png`.

Create an EC2 IAM role named `campusconnect-ec2-role-2402901520015` with the EC2 trust relationship and `AmazonSSMManagedInstanceCore`, `AmazonS3ReadOnlyAccess`; attach `CloudWatchAgentServerPolicy` if you use the CloudWatch agent. Create an instance profile with the same name. Use least privilege if adapting this beyond the guide.

## Part 4 - EFS and private RDS

1. Create EFS `campusconnect-efs-2402901520015`; disable automatic backups only if following the guide's learning setup. Add mount targets in two AZs (the PDF names `ap-south-1a` and `ap-south-1b`) and attach `cc-efs-sg-2402901520015`. Capture `p2-04-efs.png`.
2. Create RDS subnet group `cc-db-subnets-2402901520015` from both private subnets.
3. Create an RDS MySQL database in the VPC: engine MySQL 8.4.x if offered in your region, Free Tier eligible template when available, Single-AZ, 20 GiB, private subnets only, public access **No**, and security group `cc-db-sg-2402901520015`. Name the initial database `studentdb`, username `admin`, and set a strong password. Enable automated backups with 1-day retention. Record endpoint and password privately; never paste them into GitHub.
4. Wait until status is Available and capture `p2-05-rds-private.png` and `p2-06-rds-backups.png`.

## Part 5 - Web app on EC2

1. In a **local copy only**, replace all six markers at the top of `scripts/web-user-data.sh`: RDS endpoint, RDS password, EFS ID, GitHub username, roll number, and your name. Paste the script into EC2 launch user data; do not commit the filled version.
2. Launch Amazon Linux 2023, `t3.micro` (or current Free Tier eligible type), in `cc-public-a-2402901520015`, with auto-assigned public IPv4, `cc-web-sg-2402901520015` and the instance profile. Use a key pair if required by your lab.
3. Wait for EC2 status checks. User data installs the app, mounts EFS at `/mnt/efs`, starts Gunicorn and nginx, and serves HTTP on port 80. Check EC2 console output or `/var/log/campusconnect-setup.log` if setup fails.
4. Open `http://<public-ip>/` and `http://<public-ip>/health`. Health should report `database: connected` and `efs: mounted`. Capture `p2-07-app-home.png` and `p2-08-health.png`.

## Part 6 - Migrate 20 records with DMS

1. Replace the legacy password marker in a local copy of `scripts/legacy-mariadb-user-data.sh`. Launch a temporary Amazon Linux 2023 `t3.micro` in `cc-public-b-2402901520015` with public IPv4 and `cc-legacy-sg-2402901520015`. Paste the script into user data. Note its **private** IP. The script creates MariaDB database `studentdb`, table `students`, and 20 synthetic records.
2. Create DMS subnet group `cc-dms-subnets-2402901520015` using the two private subnets.
3. Create a DMS replication instance `campusconnect-dms-2402901520015` (the guide suggests `dms.t3.micro`, Single-AZ) in the VPC, public access **off**, and `cc-dms-sg-2402901520015`. Wait until Available.
4. Create source endpoint `legacy-source-2402901520015`: MariaDB, legacy server private IP, port 3306, database `studentdb`, user `legacy_user`, password from the legacy user data, SSL none for this isolated lab. Run the connection test and wait for success.
5. Create target endpoint selecting the RDS DB instance; MySQL, database `studentdb`, user `admin`, DB password, SSL none for this isolated lab. Run the test and wait for success.
6. Create migration task `campusconnect-migration-2402901520015`: select the replication instance and both endpoints; migration type **Migrate existing data**. Add a selection rule for schema `studentdb`, table `%`, action **Include**. Start the task and wait for **Load complete**. Source and target databases use the same name and student fields, so DMS loads the 20 records into the app-created `studentdb.students` table (which has additional nullable/defaulted columns).
7. In DMS table statistics, confirm 20 rows. Refresh the app and confirm all 20 students appear. Capture `p2-09-ec2-instances.png`, `p2-10-dms-source-test.png`, `p2-11-dms-target-test.png`, `p2-12-dms-done.png`, `p2-13-dms-20-rows.png`, and `p2-14-app-20-students.png`.
8. After evidence is saved, delete the migration task, both endpoints, replication instance, and temporary legacy EC2. Keep RDS, app EC2, EFS until the remaining sections are done.

## Part 7 - EFS persistence, snapshot and read replica

1. In the app, add your own small photo. Capture `p2-16-before-reboot.png`.
2. Reboot the web EC2. When it passes checks, refresh the app and confirm the photo remains. This confirms the file is on EFS. Capture `p2-17-after-reboot.png`.
3. Create a manual RDS snapshot `campusconnect-snap-2402901520015`. Capture `p2-18-snapshot.png`.
4. Open the snapshot restore page, capture `p2-19-pitr.png`, then cancel without restoring.
5. Create a read replica `campusconnect-db-replica-2402901520015` in the same region/VPC; public access **No**, security group `cc-db-sg-2402901520015`. Wait until Available, capture `p2-20-read-replica.png`, then delete the replica after evidence.

## Part 8 - Monitoring

1. Create a VPC S3 gateway endpoint `cc-s3-endpoint-2402901520015` and associate both route tables as in the guide. Capture `p2-21-s3-endpoint.png`.
2. In CloudWatch, create log group `/campusconnect/flowlogs-2402901520015` and VPC Flow Log for all traffic, 1-minute aggregation, to CloudWatch Logs. Create/use the flow logs role. Wait about 10 minutes, query logs in Logs Insights, capture `p2-22-flowlogs.png`.

   ```sql
   fields @timestamp, srcAddr, dstAddr, dstPort, action
   | filter dstPort = 80 or dstPort = 3306
   | sort @timestamp desc
   | limit 20
   ```

3. Create SNS topic `campusconnect-alerts-2402901520015` (Standard), subscribe your email, and confirm the subscription link.
4. Create a CloudWatch alarm for EC2 `CPUUtilization`, statistic Average, period 5 minutes, threshold 70%, two datapoints, missing data not breaching, SNS notification to that topic. Capture `p2-23-alarm.png`.
5. Edit the alarm threshold to 99% and capture `p2-24-alarm-email.png` when the notification arrives; return threshold to 70% afterward.

## Part 9 - Evidence, README and cleanup

Add a diagram based on `docs/architecture.svg` (or recreate it in draw.io), a cost estimate from AWS Pricing Calculator, your screenshots, and a short README reflection. Use a fresh browser/incognito tab if content looks cached.

Evidence checklist from the guide:

`p2-01-vpc-resource-map.png`, `p2-02-db-sg-rules.png`, `p2-03-nacl-rules.png`, `p2-04-efs.png`, `p2-05-rds-private.png`, `p2-06-rds-backups.png`, `p2-07-app-home.png`, `p2-08-health.png`, `p2-09-ec2-instances.png`, `p2-10-dms-source-test.png`, `p2-11-dms-target-test.png`, `p2-12-dms-done.png`, `p2-13-dms-20-rows.png`, `p2-14-app-20-students.png`, `p2-15-dms-deleted.png`, `p2-16-before-reboot.png`, `p2-17-after-reboot.png`, `p2-18-snapshot.png`, `p2-19-pitr.png`, `p2-20-read-replica.png`, `p2-21-s3-endpoint.png`, `p2-22-flowlogs.png`, `p2-23-alarm.png`, `p2-24-alarm-email.png`, `p2-25-cleanup.png`.

Delete resources only after the trainer has checked the screenshots. Follow the requested order: RDS database and snapshot -> EC2 -> EFS -> alarm, SNS topic, log group -> S3 endpoint and flow log -> VPC. Also remove any remaining DMS subnet group, RDS subnet group, security groups, IAM roles/instance profiles, and route-table associations as required by AWS dependency errors. Read replica must be deleted before its source DB. Confirm EC2 and RDS lists are empty and EFS is deleted. Capture `p2-25-cleanup.png`.

Final checklist: four subnets/two AZs/one IGW/two route tables; app health shows DB connected and EFS mounted; RDS is private and its SG admits 3306 only from web and DMS; DMS loaded 20; photo remains after reboot; snapshot taken and replica reached Available; flow logs query returns rows; alarm email received; repo has app/scripts/README/docs/screenshots and no secrets; at least 10 meaningful commits on different days as the course guide requires.
