# Hosting cost reference

The proposed demo can start around $70 to $130 per month before LLM usage.
That estimate assumes one host, a limited number of admitted games, and no
availability guarantee. The simulation workload has not been measured on the
proposed AWS machines. Room capacity is therefore a sensitivity input, not an
established result. See [Byplay 2.0](byplay2.md) for the service design and
[LLM-player costs](llm_costs.md) for inference, which can dominate this bill.

Prices were checked October 1, 2026. Figures are USD, use 730 hours per month,
and exclude tax, developer time, support plans, paid inference, and promotional
credits. Rounded totals are planning estimates, not AWS quotes.

## Portable deployment

Package the web server, Thaw session worker, and Postgres as separate container
services. Start with Docker Compose on one Linux host, Caddy for origin HTTPS,
and a CDN for versioned viewer assets and the public HTTPS/WebSocket endpoint.
Keep database and sim sockets private. Supply configuration and secrets at
launch; game behavior must not depend on AWS APIs.

On AWS, use Lightsail initially if a sustained test confirms sufficient CPU.
Use S3 or compatible object storage for backups and static artifacts, with a
replaceable mail and OIDC provider. Publish browser assets atomically with the
compatible worker version. Run the database on the demo host with daily
off-host backups and a tested restore. This deliberately accepts a single
failure domain. Managed Postgres and multiple worker hosts are later upgrades.

When moving to several hosts, keep the API's room-to-worker routing stable,
allocate workers through a replaceable launcher, and add drain-aware admission.
Use an ordinary VM pool or ECS workers; no Kubernetes or Fly-specific runtime
is needed. The same containers and Postgres should run on another cloud.

## Lean demo budget

[Lightsail Linux/Unix public-IPv4 bundles](https://aws.amazon.com/lightsail/pricing/)
list an 8 GB, 2-vCPU host at $44/month and a 16 GB, 4-vCPU host at $84/month,
including disk and bundled transfer. Use the $84 host as the initial demo
baseline, with a conservative five-running-game admission cap until measured.
The $44 host is a lower-cost option after testing. Burstable CPU must survive
hours of load, not just a short startup benchmark.

| Component | Smaller candidate | Initial baseline |
| --- | ---: | ---: |
| Host, disk, and bundled public IPv4 | $44 | $84 |
| CDN planning allowance | $15 | $15 |
| Backups, extra object storage, email, bounded logs, and monitoring allowance | $10 to $30 | $10 to $30 |
| Monthly infrastructure total | $69 to $89 | $109 to $129 |

[CloudFront pricing](https://aws.amazon.com/cloudfront/pricing/) lists the Pro
flat-rate plan at $15 per distribution per month. Its
[plan documentation](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/flat-rate-pricing-plan.html)
lists 10 million requests and 50 TB of transfer. Validate eligibility and usage
policy when creating the distribution; no-overage wording is not an unlimited
capacity promise or a waiver of other AWS charges. WebSocket and dynamic-route
behavior must be exercised in the actual distribution.

The ancillary allowance includes ordinary low-volume demo use, not unlimited
logs or a managed database. Domain registration is an additional small annual
expense. Backups, image registries, requests, and unexpected origin egress must
be included in the real bill review. Do not add NAT gateways and several
private endpoints to this single-host deployment by default.

## Sustained VM pool sensitivity

Use a 4-vCPU, 16 GiB x86 host as the reference non-burstable worker node. The
arithmetic below assumes $0.192/hour for compute, $0.005/hour for one public
IPv4, and an $8/month disk allowance: $151.81 per node-month. The compute rate
is a planning input for an m6i.xlarge-sized host; re-quote the chosen region and
instance through [EC2 pricing](https://aws.amazon.com/ec2/pricing/on-demand/)
before launch. The [VPC price](https://aws.amazon.com/vpc/pricing/) supports the
IPv4 rate. Do not imply a current measured room count from the instance name.

Reserve one vCPU per node for service overhead and operational headroom. If a
game needs 0.10, 0.25, or 0.50 sustained vCPU, the CPU-only room limits are 30,
12, and 6. Memory, networking, and scheduling may reduce them. The estimates
include $30/month shared service allowance for one node and $80 for several
nodes. Those allowances are placeholders for CDN, routing, persistence, and
monitoring, not a highly available managed-service specification.

| Peak running games | At 0.10 vCPU/game | At 0.25 vCPU/game | At 0.50 vCPU/game |
| --- | ---: | ---: | ---: |
| 5 | 1 node, $182 | 1 node, $182 | 1 node, $182 |
| 25 | 1 node, $182 | 3 nodes, $535 | 5 nodes, $839 |
| 100 | 4 nodes, $687 | 9 nodes, $1,446 | 17 nodes, $2,661 |

Formula: nodes = ceiling(peak games / rooms per node). Monthly cost = nodes
times $151.81 plus the shared allowance. These hosts are billed while idle;
games per month alone cannot determine the required pool. Peak concurrency,
game duration, and utilization matter. A production availability target would
add spare capacity, a durable database, and explicitly priced routing.

## Fargate alternative

The [Fargate US East Linux/x86 example](https://aws.amazon.com/fargate/pricing/)
uses $0.000011244 per vCPU-second and $0.000001235 per GB-second. These convert
to $0.0404784 per vCPU-hour and $0.004446 per GB-hour. Assuming 20 minutes of
billed runtime per room, including no extra startup or idle time:

| Allocation per game | Compute per game | Compute for 10,000 games |
| --- | ---: | ---: |
| 0.25 vCPU, 0.5 GB | $0.00411 | $41 |
| 0.5 vCPU, 1 GB | $0.00823 | $82 |
| 1 vCPU, 2 GB | $0.01646 | $165 |

These are allocation scenarios, not proof that the worker fits them. Image
download/startup time, minimum billing, worker lifespan, public IPv4, logs,
routing, database, storage, and network charges are additional. Longer games
increase compute linearly. Container-per-game startup and persistent socket
routing need validation before selecting this model.

An always-on service shaped like C-note's deployment starts much higher: a
4-vCPU/8-GB Fargate task is about $144/month before networking or database.
An [ALB](https://aws.amazon.com/elasticloadbalancing/pricing/) has a roughly
$16.43 monthly hourly base plus LCUs and public IPv4. One
[NAT gateway](https://aws.amazon.com/vpc/pricing/) at $0.045/hour costs $32.85
before IPv4 and data processing. Five
[interface endpoints](https://aws.amazon.com/privatelink/pricing/) across two
availability zones at $0.01 per endpoint-ENI-hour add about $73. With database,
storage, CDN, logs, and email allowances, roughly $300 to $450/month is a
reasonable starting sensitivity. It is not a resilience-equivalent quote.

## Traffic and browser delivery

The existing art and WASM bundles make cold loading a material part of the
experience. Use 30 MB per cold browser load as a planning input, not a measured
current complete package. Suppose a 20-minute game has two browser clients and
each receives 10 to 50 KB/second of filtered updates. Live transfer is 24 to
120 MB per game. Two cold loads add 60 MB, giving 84 to 180 MB per game:

| Games/month | Approximate browser transfer |
| --- | ---: |
| 1,000 | 84 to 180 GB |
| 10,000 | 0.84 to 1.8 TB |
| 100,000 | 8.4 to 18 TB |

Asset caching lowers repeat visits; additional players, spectators, longer
games, and larger observations raise transfer. HTTP polling can exhaust a
request allowance independently of bytes: two clients polling once a second
for 20 minutes make 2,400 requests per game, or 24 million for 10,000 games.
Prefer the event stream and measure its actual request accounting and bytes.
Price origin transfer separately when it is not covered by the deployment's
CDN or host terms.

## Measurements required before widening admission

The [existing headless sample](../../reboot/platform_i6_slice.md) ran 300
no-command steps on a 32-logical-CPU workstation. It reported about 315 ticks
per second and 71 MiB sampled RSS for one instance; four instances together
reported about 976 ticks per second and 192 MiB. That short debug workload is
neither an AWS capacity result nor a full player session.

Run full release-build games on the selected host with scripted players,
commander projections, orders, serialization, and actual browser sockets.
Measure CPU, peak RSS, event bytes, scheduler lag, command-result latency, and
web-serving health over several hours and simultaneous cold starts. Keep
headroom for the database and worker cleanup. Use that result to replace the
vCPU/game input and increase the admission cap. Record the command, workload,
host, result, and limits once; no new bookkeeping CI gate is needed.
