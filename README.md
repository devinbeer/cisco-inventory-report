# Cisco Device Inventory Script

A Python script that connects to a list of Cisco network devices via SSH (using Netmiko), collects device version and interface data (parsed via Genie), and exports the results to a CSV file.

## Features

- Reads a device inventory from a YAML file
- Prompts for SSH username/password at runtime (not stored in code or config)
- Connects to each device sequentially via Netmiko
- Runs `show version` and `show ip interface brief`, parsed using Genie (`use_genie=True`)
- Extracts: `hostname`, `platform`, `os`, `software version`, and `management IP`
- Handles IOS vs. IOS XE version key differences automatically
- Appends parsed results to `output.csv`
- Catches and reports SSH timeout, authentication, and general exceptions per-device without halting the run

## Requirements

- Python 3.x
- [Netmiko](https://github.com/ktbyers/netmiko)
- [PyYAML](https://pyyaml.org/)
- Genie/pyATS (required for `use_genie=True` parsing support in Netmiko)

Install dependencies:

```bash
pip install netmiko pyyaml genie pyats
```

## Configuration

Edit `inventory.yaml` with your actual values:

```yaml
device_type: cisco_ios
mgmt_interface: VlanXX  # Replace with your management VLAN interface name
hosts:
  - hostname1
  - hostname2
  - hostname3
```

**Notes:**
- All hosts in this file must share the same `device_type`. This script does not currently support multiple device types in a single inventory file.
- `mgmt_interface` must match the interface name as it appears in `show ip interface brief` output on your devices (e.g., `Vlan2`, `Loopback0`, etc.).

## Usage

```bash
python inventory.py
```

You will be prompted for:
- SSH username
- SSH password (hidden input via `getpass`)

Results are printed to the console and appended to `output.csv` in the script's directory. If `output.csv` does not exist, it will be created with a header row.

## Output Format

`output.csv` columns:

| hostname | platform | os | sw_version | mgmt_ip |
|----------|----------|----|-----------|---------|

## Known Limitations

- **Management interface is configurable via `mgmt_interface` in `inventory.yaml`**, but the script still assumes a single, consistent management interface name across all hosts in the inventory. Devices without that interface, or where the management IP is assigned elsewhere, will cause a `KeyError`/unexpected error for that device.
- **Single `device_type` per run** — the inventory YAML applies one `device_type` to all listed hosts.
- **Software version detection** (IOS vs. IOS XE) relies on a `try`/`except KeyError` check for the `xe_version` key rather than an explicit OS-type check.
- Credentials are requested once and reused for all devices in the inventory; per-device credentials are not supported.
