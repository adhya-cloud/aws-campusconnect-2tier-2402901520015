# Cost estimate worksheet

No dollar amount is prefilled because AWS prices depend on region, account eligibility, exact options, running time, and data transfer. Enter your selected region and actual service settings into the [AWS Pricing Calculator](https://calculator.aws/) before launching resources, then save its estimate and date with your project evidence.

| Service | What to estimate | Cost control |
|---|---|---|
| EC2 | Web `t3.micro` and temporary legacy `t3.micro`, hours, EBS volumes, public IPv4 | Stop/delete legacy host immediately after DMS. Stop web host when not demoing. |
| RDS | MySQL Single-AZ instance hours, 20 GiB storage, backup/snapshot storage, read replica hours | Replica and snapshots persist until deleted. Free Tier eligibility varies. |
| DMS | `dms.t3.micro` replication instance hours, storage, transfer | Run migration in one sitting; delete task, endpoints and instance after screenshots. |
| EFS | Standard storage and throughput, mount-target availability | Delete EFS after trainer review and check remaining file system. |
| CloudWatch | Flow Logs ingestion/storage, log retention, metrics and alarm | Remove flow log/log group after evidence. Set log retention. |
| Network | Public IPv4, internet egress, cross-AZ traffic and endpoints | Choose one region; use the guide's gateway endpoint, avoid leaving test resources running. |

The guide warns that RDS, DMS and replica resources can cost money per hour. These lab settings are not necessarily free, even where a console template says “Free Tier”. Keep a note of expected total cost and the start/end time for each hourly resource.
