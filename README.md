# Platform engineering lab

How do you propose maintenance for a mixed fleet without putting two members of the same failure domain in one batch? How do you stop a release when the backup check is missing?

[Infrastructure case study](https://raul-herrera.regalchess1.chatgpt.site/#automation) · [Interactive release gate](https://raul-herrera.regalchess1.chatgpt.site/#demo)

## Run locally

Use Python 3.10+ from the repository root. No packages or credentials required.

```sh
python3 -m unittest -v
python3 planner.py
python3 gate.py healthy.json
python3 gate.py degraded.json  # expected exit 1
```

| Component | Decision | Expected result |
| --- | --- | --- |
| [Planner](planner.py) | Normalize IDs before grouping. Hold every duplicate and require explicit readiness. | First wave includes demo-01 and demo-03. The second contains demo-02. |
| [Release gate](gate.py) | Require tests, a verified backup, healthy service, errors ≤ 1% and p95 ≤ 300 ms. | Healthy passes. Degraded fails both metrics. Unverified fails backup. |
| [Ansible play](preview.yml) | Calculate the plan locally and check a simulated report. | No remote hosts or changes. |
| [Terraform](network/main.tf) | Reserve stable /24 slots in an illustrative Azure VNet /20. | Three non-overlapping ranges. No provider or cloud resources. |

The planner uses deterministic first-fit batching. It assumes the inventory explicitly identifies failure domains. It cannot infer service quorum or authorize downtime. The gate returns 0 for pass, 1 for hold and 2 for a usage or input error. Thresholds are illustrative.

## Optional infrastructure checks

With Ansible Core and Terraform 1.6+ installed, run these separately. The playbook runs read-only local Python commands even in check mode.

```sh
ansible-playbook -i localhost, preview.yml --check
terraform -chdir=network init -backend=false
terraform -chdir=network test
```

Try changing the backup check to the string "true" or duplicating a record in [fleet.json](fleet.json). The tests explain why neither can pass as trusted input.

## About this sample

A new, AI-assisted demonstration built with synthetic fixtures. Production source, private configuration and historical project test suites are excluded. Results here describe the sample only.

[Raúl Herrera · Portfolio](https://raul-herrera.regalchess1.chatgpt.site) · [LinkedIn](https://www.linkedin.com/in/raul-herrera-890330190/?locale=en-US)

[Platform engineering](https://github.com/rehp-sec/platform-engineering-lab) · [Security automation](https://github.com/rehp-sec/security-automation-lab) · [Data pipelines](https://github.com/rehp-sec/reliable-data-pipelines)
