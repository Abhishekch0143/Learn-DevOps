# 🚀 Ansible Connect

### Interactive SSH Connection Manager for Ansible-Based Infrastructure

Ansible Connect is a lightweight Python-based CLI utility designed to simplify server access and navigation using existing Ansible inventory files.

It provides an interactive terminal interface to browse infrastructure hosts, navigate Ansible groups, search servers and establish SSH connections without manually looking up IP addresses or constructing SSH commands.

## ✨ Features

- **Ansible Inventory Integration:** Supports YAML and INI inventory formats.
- **Interactive Host Selection:** Browse and connect to servers through a terminal menu.
- **Group-Wise Navigation:** Navigate Ansible inventory groups and nested group hierarchies.
- **Host Search & Filtering:** Search hosts using hostname, IP address or group name.
- **Dynamic SSH Configuration:** Automatically extracts SSH connection parameters from inventory variables.
- **Multiple Inventory Support:** Load multiple inventory files simultaneously.
- **SSH Configuration Support:** Supports custom usernames, ports, private keys, ProxyJump and additional SSH arguments.
- **Global CLI Access:** Launch the application from any Linux directory using a custom command.

## 🛠️ Tech Stack

| Technology | Purpose |
|---|---|
| Python 3 | Application development |
| Ansible | Inventory management |
| OpenSSH | Remote server connectivity |
| simple-term-menu | Interactive terminal interface |
| JSON | Inventory data processing |
| Linux | Execution environment |

## 🏗️ Architecture

```text
              Administrator
                    |
                    v
             Ansible Connect
                    |
                    v
             Inventory Loader
                    |
                    v
           Ansible Inventory
                    |
                    v
            Inventory Parser
                    |
          +---------+---------+
          |                   |
          v                   v
    Group Navigation     Host Search
          |                   |
          +---------+---------+
                    |
                    v
              Host Selection
                    |
                    v
            SSH Command Builder
                    |
                    v
               OpenSSH
                    |
                    v
             Remote Server
```

## 📋 Prerequisites

- Linux operating system
- Python 3
- Ansible
- OpenSSH client
- Valid Ansible inventory
- SSH access to target servers

## 📦 Installation

**1. Clone the repository**

```bash
git clone <YOUR_GITHUB_REPOSITORY_URL>
cd ansible-connect
```

**2. Create a virtual environment**

```bash
python3 -m venv venv
source venv/bin/activate
```

**3. Install dependencies**

```bash
pip install ansible simple-term-menu
```

**4. Run the application**

```bash
python ssh_manager.py -i /path/to/inventory.yml
```

## ⚙️ Global Command Setup

To make Ansible Connect accessible system-wide on Linux:

```bash
sudo mkdir -p /opt/ansible-connect
```

Create a dedicated virtual environment:

```bash
sudo python3 -m venv /opt/ansible-connect/venv
```

Install dependencies:

```bash
sudo /opt/ansible-connect/venv/bin/pip install ansible simple-term-menu
```

Copy the application to the installation directory:

```bash
sudo cp ssh_manager.py /opt/ansible-connect/
```

Configure the first line of `ssh_manager.py`:

```python
#!/opt/ansible-connect/venv/bin/python
```

Make the script executable:

```bash
sudo chmod +x /opt/ansible-connect/ssh_manager.py
```

Create the global command:

```bash
sudo ln -s /opt/ansible-connect/ssh_manager.py \
/usr/local/bin/ansible-connect
```

Launch from anywhere:

```bash
ansible-connect
```

## 🚀 Usage

**Launch with default inventory:**

```bash
ansible-connect
```

**Specify an inventory file:**

```bash
ansible-connect -i /path/to/inventory.yml
```

**Load multiple inventories:**

```bash
ansible-connect -i inventory1.yml -i inventory2.yml
```

**Use the ANSIBLE_INVENTORY environment variable:**

```bash
export ANSIBLE_INVENTORY=/path/to/inventory.yml
ansible-connect
```

## 🖥️ Application Interface

**Main Menu**

```text
=== ANSIBLE SSH CONNECTION MANAGER ===

➜ 1. View All Hosts
  2. Browse Hosts by Group
  3. Search / Filter Hosts
  4. Exit
```

**Group-Wise Navigation**

```text
=== SELECT ANSIBLE GROUP ===

➜ SouthZone (15 hosts)
  EastZone (12 hosts)
  Analytical (8 hosts)
  Database (4 hosts)
  ← Back
```

**Host Selection**

```text
=== GROUP: SouthZone ===

➜ south-analytical-01   10.10.1.21
  south-analytical-02   10.10.1.22
  south-manager-01     10.10.1.23
  ← Back
```

*Terminal outputs above are illustrative examples.*

## 🔐 SSH Configuration

Ansible Connect dynamically reads the following inventory variables:

| Variable | Description |
|---|---|
| `ansible_host` | Remote IP or hostname |
| `ansible_user` | SSH username |
| `remote_user` | Alternative SSH username |
| `ansible_port` | SSH port |
| `ansible_ssh_private_key_file` | SSH private key |
| `ansible_private_key_file` | Alternative private key variable |
| `ansible_ssh_common_args` | Additional SSH arguments |
| `ansible_ssh_extra_args` | Extra SSH arguments |

## 📁 Project Structure

```text
ansible-connect/
│
├── ssh_manager.py
├── README.md
├── requirements.txt
└── .gitignore
```

## 🔒 Security Considerations

- Prefer SSH key-based authentication.
- Keep private keys protected with appropriate filesystem permissions.
- Do not commit passwords, private keys or sensitive inventory files.
- Review SSH connection configurations before connecting to production servers.

## 📌 Project Status

**Version:** 1.0.0  
**Status:** Initial implementation completed

Ansible Connect is an evolving infrastructure utility built to simplify everyday server access and navigation in Ansible-managed environments.

---

**Built with Python, Ansible and OpenSSH.**
