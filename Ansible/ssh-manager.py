#!/opt/ansible-connect/venv/bin/python

import argparse
import json
import os
import shlex
import shutil
import subprocess
import sys

from simple_term_menu import TerminalMenu


def get_inventory_files(args):
    if args.inventory:
        return args.inventory

    env_inventory = os.environ.get("ANSIBLE_INVENTORY")
    if env_inventory:
        return [env_inventory]

    if os.path.exists("./inventory"):
        return ["./inventory"]

    return ["/etc/ansible/hosts"]


def load_inventory(inventory_files):
    command = ["ansible-inventory"]

    for inventory in inventory_files:
        command.extend(["-i", inventory])

    command.append("--list")

    try:
        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            check=True
        )
        return json.loads(result.stdout)

    except FileNotFoundError:
        print("Error: ansible-inventory is not installed.")
        sys.exit(1)

    except subprocess.CalledProcessError as error:
        print("Error reading Ansible inventory:")
        print(error.stderr)
        sys.exit(1)

    except json.JSONDecodeError:
        print("Error: Invalid inventory JSON returned by Ansible.")
        sys.exit(1)


# Get all hosts belonging to a group, including child groups.
def get_group_hosts(group, inventory, visited=None):
    if visited is None:
        visited = set()

    if group in visited:
        return set()

    visited.add(group)

    group_data = inventory.get(group, {})

    if not isinstance(group_data, dict):
        return set()

    hosts = set(group_data.get("hosts", []))

    for child in group_data.get("children", []):
        hosts.update(
            get_group_hosts(child, inventory, visited)
        )

    return hosts


def get_hosts(inventory):
    hostvars = inventory.get("_meta", {}).get("hostvars", {})

    groups = {
        group: data
        for group, data in inventory.items()
        if isinstance(data, dict)
        and group not in ("_meta", "all", "ungrouped")
    }

    group_members = {
        group: get_group_hosts(group, inventory)
        for group in groups
    }

    hosts = []

    for hostname, variables in hostvars.items():
        ip = variables.get("ansible_host", hostname)

        host_groups = [
            group
            for group, members in group_members.items()
            if hostname in members
        ]

        hosts.append({
            "name": hostname,
            "ip": ip,
            "groups": host_groups,
            "variables": variables
        })

    return sorted(hosts, key=lambda host: host["name"].lower())


def connect(host):
    variables = host["variables"]

    destination = str(
        variables.get("ansible_host", host["name"])
    )

    command = ["ssh"]

    username = variables.get(
        "ansible_user",
        variables.get("remote_user")
    )

    port = variables.get("ansible_port")

    key = variables.get(
        "ansible_ssh_private_key_file",
        variables.get("ansible_private_key_file")
    )

    if username:
        command.extend(["-l", str(username)])

    if port:
        command.extend(["-p", str(port)])

    if key:
        command.extend(["-i", os.path.expanduser(str(key))])

    for option in ("ansible_ssh_common_args", "ansible_ssh_extra_args"):
        value = variables.get(option)
        if value:
            command.extend(shlex.split(str(value)))

    command.append(destination)

    print(f"\nConnecting to {host['name']} ({destination})...")
    print("Command:", shlex.join(command))
    print("-" * 55)

    try:
        os.execvp(command[0], command)

    except FileNotFoundError:
        print("Error: SSH client is not installed.")
        sys.exit(1)

    except OSError as error:
        print(f"SSH execution failed: {error}")
        sys.exit(1)


# Reusable terminal menu
def show_menu(entries, title):
    terminal_menu = TerminalMenu(
        entries,
        title=title,
        menu_cursor="➜ ",
        menu_cursor_style=("fg_cyan", "bold"),
        menu_highlight_style=("fg_green", "bold"),
        cycle_cursor=True,
        clear_screen=False
    )

    return terminal_menu.show()


# Display hosts belonging to a selected list
def show_hosts(hosts, title):
    if not hosts:
        print("\nNo hosts found.")
        input("\nPress ENTER to continue...")
        return

    menu_entries = []

    for host in hosts:
        groups = ", ".join(host["groups"]) or "ungrouped"

        menu_entries.append(
            f"{host['name']:<25} "
            f"{str(host['ip']):<18} "
            f"[{groups}]"
        )

    menu_entries.append("← Back")

    print(f"\nFound {len(hosts)} machines.\n")

    selected = show_menu(
        menu_entries,
        title=title + "\nUse UP/DOWN arrows and ENTER to connect."
    )

    if selected is None or selected == len(hosts):
        return

    connect(hosts[selected])


# Group-wise navigation
def browse_groups(inventory, hosts):
    groups = sorted(
        group
        for group, data in inventory.items()
        if isinstance(data, dict)
        and group not in ("_meta", "all", "ungrouped")
        and get_group_hosts(group, inventory)
    )

    if not groups:
        print("\nNo Ansible groups found.")
        input("\nPress ENTER to continue...")
        return

    group_entries = []

    for group in groups:
        count = len(get_group_hosts(group, inventory))

        group_entries.append(
            f"{group:<30} ({count} hosts)"
        )

    group_entries.append("← Back")

    selected = show_menu(
        group_entries,
        "=== SELECT ANSIBLE GROUP ===\n"
        "Select a group to view its hosts."
    )

    if selected is None or selected == len(groups):
        return

    selected_group = groups[selected]

    group_hostnames = get_group_hosts(
        selected_group, inventory
    )

    group_hosts = [
        host for host in hosts
        if host["name"] in group_hostnames
    ]

    show_hosts(
        group_hosts,
        f"=== GROUP: {selected_group} ==="
    )


# Search hosts by hostname, IP or group
def search_hosts(hosts):
    print("\n=== SEARCH HOSTS ===")
    search_term = input(
        "Enter hostname / IP / group name: "
    ).strip().lower()

    if not search_term:
        print("Search cannot be empty.")
        input("\nPress ENTER to continue...")
        return

    filtered_hosts = [
        host for host in hosts
        if search_term in host["name"].lower()
        or search_term in str(host["ip"]).lower()
        or any(
            search_term in group.lower()
            for group in host["groups"]
        )
    ]

    show_hosts(
        filtered_hosts,
        f"=== SEARCH RESULTS: {search_term} ==="
    )


def main():
    parser = argparse.ArgumentParser(
        description="Interactive Ansible SSH Connection Manager"
    )

    parser.add_argument(
        "-i",
        "--inventory",
        action="append",
        help="Inventory file (can be specified multiple times)"
    )

    args = parser.parse_args()

    if not shutil.which("ansible-inventory"):
        print("Please install Ansible first.")
        sys.exit(1)

    if not shutil.which("ssh"):
        print("Please install OpenSSH client first.")
        sys.exit(1)

    inventory_files = get_inventory_files(args)

    for inventory_file in inventory_files:
        if not os.path.exists(inventory_file):
            print(f"Inventory file not found: {inventory_file}")
            sys.exit(1)

    print("\nLoading Ansible inventory...")

    inventory = load_inventory(inventory_files)
    hosts = get_hosts(inventory)

    if not hosts:
        print("No hosts found in inventory.")
        sys.exit(0)

    print(f"\nFound {len(hosts)} machines.")

    while True:
        menu_entries = [
            "1. View All Hosts",
            "2. Browse Hosts by Group",
            "3. Search / Filter Hosts",
            "4. Exit"
        ]

        selected = show_menu(
            menu_entries,
            "\n=== ANSIBLE SSH CONNECTION MANAGER ===\n"
            "Use UP/DOWN arrows and ENTER to select."
        )

        if selected is None or selected == 3:
            print("\nExiting.")
            break

        elif selected == 0:
            show_hosts(
                hosts,
                "=== ALL ANSIBLE HOSTS ==="
            )

        elif selected == 1:
            browse_groups(inventory, hosts)

        elif selected == 2:
            search_hosts(hosts)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nExiting.")
