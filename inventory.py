import os
from netmiko import ConnectHandler
from netmiko.exceptions import (NetmikoTimeoutException, NetmikoAuthenticationException)
import getpass
import yaml
import csv


with open("inventory.yaml", "r") as file:
    devices = yaml.safe_load(file)

device_type = devices["device_type"]
inventory = devices["hosts"]
mgmt_interface = devices["mgmt_interface"]


def get_version(net_connect):
    version = net_connect.send_command("show version", use_genie=True, raise_parsing_error=True)
    return version


def get_interface(net_connect):
    interfaces = net_connect.send_command("show ip interface brief", use_genie=True, raise_parsing_error=True)
    return interfaces

        
def device_connect(inventory):
    username = input("Username: ")
    pwd = getpass.getpass()

    for host in inventory:
        device = {
            "device_type": device_type,
            "host": host,
            "username": username,
            "password": pwd,
        }

        try:
            # Establish SSH connection and run commands
            with ConnectHandler(**device) as net_connect:
                show_version = get_version(net_connect)
                show_int = get_interface(net_connect)
            
            parse_output(show_version, show_int)
           
        
        except NetmikoTimeoutException:
            print(f"Could not reach {host} - device unreachable or SSH not responding.")
        except NetmikoAuthenticationException:
            print(f"Authentication failed on {host} - check credentials.")
        except Exception as e:
            print(f"Unexpected error on {host}: {e}")


def parse_output(show_version, show_int):
    hostname = show_version["version"]["hostname"]
    platform = show_version["version"]["platform"]
    os = show_version["version"]["os"]

    # Attempt to grab IOS XE version; assume legacy IOS if not detected
    try:
        sw_version = show_version["version"]["xe_version"]
    except KeyError as e:
        sw_version = show_version["version"]["version"]

    mgmt_ip = show_int["interface"][mgmt_interface]["ip_address"]
    print(hostname+','+platform+','+os+','+sw_version+','+mgmt_ip)
    parsed_data = [hostname, platform, os, sw_version, mgmt_ip]

    export_csv(parsed_data)


def export_csv(parsed_data):
    csv_file = "output.csv"
    file_exists = os.path.isfile(csv_file)
    headers = ["hostname", "platform", "os", "sw_version", "mgmt_ip"]

    with open ("output.csv", mode="a", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        if not file_exists:
            writer.writerow(headers)
        writer.writerow(parsed_data)


def main():
    device_connect(inventory)

main()
