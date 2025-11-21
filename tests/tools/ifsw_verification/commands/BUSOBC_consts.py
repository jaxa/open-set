#!/usr/bin/python3
# coding: utf-8
# ----------------------------------------------------------------------
# Copyright 2025 Japan Aerospace Exploration Agency (JAXA)
# Licensed under the Apache License, Version 2.0 (see LICENSE for details).
# SPDX-License-Identifier: Apache-2.0
# ----------------------------------------------------------------------
""" 
# About 
- constants definition for verification tool

"""
# ---------------------------------------------------------------------------
# global variables（shared by status_command_server and status_command_handler）
# ---------------------------------------------------------------------------
global response_sequence_id 

# ---------------------------------------------------------------------------
# list of control commands
# ---------------------------------------------------------------------------
commandLIST = [
    "0x00-GetTelemetry",
    "0x01-GetLog",
    "0x02-Shutdown",
    "0x10-PowerOnDevice",
    "0x11-RestoreOS",
    "0x12-RestoreFile",
    "0x21-DeployApp",
    "0x22-GetAppInfo",
    "0x24-GetFile",
    "0x25-ExecuteApp",
    "0x27-GetResult",
    "0x60-MoveFile",
    "0x61-NotifyGetFile",
    "0x62-GetDirectory",
    "0x63-DeleteFile",
    "0x70-ExecuteCommand",
]

# ---------------------------------------------------------------------------
# target identifier 
# ---------------------------------------------------------------------------
MOBC_ASCII = [0x4D, 0x4F, 0x42, 0x43]
BOBC_ASCII = [0x51, 0x4F, 0x42, 0x43]

# ---------------------------------------------------------------------------
# configuration for communication
# ---------------------------------------------------------------------------
IP_MISSION_OBC = "192.168.0.3"
IP_BUS_OBC = "192.168.0.4"
CONTROL_COMMAND_PORT = 4000  # port number
STATUS_COMMAND_PORT = 4003 # port number

HEADER_SIZE = 18  # size of original header for JSON command file [byte]
HEADER_FORMAT = ">BBBBIIBBI"  # format for original header
COM_HANDLER_TIMEOUT = 300  # Timeout setting [s]
MAX_RECEIVE_LENGTH = 1518  # Maximum Segment Size (MSS) for a packet

DIR_JSON = "./JSON"  # directories for JSON command file
DIR_EXJSON = "./EX_JSON"  # directories for EXJSON command file (header attached)

# ---------------------------------------------------------------------------
# command response code
# ---------------------------------------------------------------------------
E_OK = 0  # accepted
ER_UNDEF_ID = 1  # invalid command ID
ER_COMMAND_EXE = 2  # invalid parameter / mulfunction of the command
ER_TIMEOUT = 3  # timeout detected

# ---------------------------------------------------------------------------
# configuration for status monitoring
# ---------------------------------------------------------------------------
RECORD_TIME = "I"
RECORD_COMMAND = "BBBBBBBBB"
RECORD_SYSTEM = "BHHH"
RECORD_SERVICE = "IB"
RECORD_CPU_GPU = "BHHHBeeBB"
RECORD_COMM = "eHHH"
RECORD_STORAGE = "eIIBHHBB"
RECORD_FPGA = ""
RECORD_DISK_USAGE = "BB"
RECORD_CONTAINER = "BB"
RECORD_HEALTH = "eeeeeeeeeeeeeeee"
RECORD_FDIR_EVENT = "H"

TELEMETRY_FIELDS = [
    # ======== Time ==========#
    "unix_time",
    # ======== Command Response ==========#
    "command_counter",
    "reject_counter",
    "last_command_code",
    "last_reject_command_code",
    "reject_code",
    "client_status_command_counter",
    "client_status_reject_counter",
    "client_status_last_command_code",
    "client_status_last_reject_command_code",

    # ======== System Status ==========#
    "shutdown_request",
    "dmesg_length",
    "dmesg_error",
    "syslog_error",
    "system_uptime",

    # ======== Service Status ==========#
    "service_stat",
    "status_failed_num",

    # ======== CPU/GPU Status ==========#
    "cpu_load_ratio",
    "cpu_frequency",
    "processes_running",
    "ram_free",
    "amd_rocm_smi_utilization_gpu",
    "amd_rocm_smi_clocks_current_memory",
    "amd_rocm_smi_clocks_current_sm",
    "gpu_vram_usage",
    "gpu_gtt_usage",

    # ======== Communication ==========#
    "throughput",
    "tcp_received_packet",
    "tcp_sent_packet",
    "net_err_in",
    "net_err_out",
    "net_drop_in",
    "net_drop_out",

    # ======== Storages Status ==========#
    "storage_temperature[0]",
    "storage_power_on_hours[0]",
    "storage_power_cycle_count[0]",
    "storage_error_information_log_entries[0]",
    "storage_available_spare[0]",
    "storage_critical_warning[0]",
    "storage_percentage_used[0]",
    "storage_unsafe_shutdowns[0]",
    "storage_media_and_data_integrity_errors[0]",
    "storage_raw_read_error_rate[0]",
    "storage_reallocated_sector_ct[0]",
    "storage_hardware_ecc_recovered[0]",
    "storage_reallocated_event_count[0]",
    "storage_offline_uncorrectable[0]",
    "storage_udma_crc_error_count[0]",
    "storage_temperature[1]",
    "storage_power_on_hours[1]",
    "storage_power_cycle_count[1]",
    "storage_error_information_log_entries[1]",
    "storage_available_spare[1]",
    "storage_critical_warning[1]",
    "storage_percentage_used[1]",
    "storage_unsafe_shutdowns[1]",
    "storage_media_and_data_integrity_errors[1]",
    "storage_raw_read_error_rate[1]",
    "storage_reallocated_sector_ct[1]",
    "storage_hardware_ecc_recovered[1]",
    "storage_reallocated_event_count[1]",
    "storage_offline_uncorrectable[1]",
    "storage_udma_crc_error_count[1]",
    "storage_temperature[2]",
    "storage_power_on_hours[2]",
    "storage_power_cycle_count[2]",
    "storage_error_information_log_entries[2]",
    "storage_available_spare[2]",
    "storage_critical_warning[2]",
    "storage_percentage_used[2]",
    "storage_unsafe_shutdowns[2]",
    "storage_media_and_data_integrity_errors[2]",
    "storage_raw_read_error_rate[2]",
    "storage_reallocated_sector_ct[2]",
    "storage_hardware_ecc_recovered[2]",
    "storage_reallocated_event_count[2]",
    "storage_offline_uncorrectable[2]",
    "storage_udma_crc_error_count[2]",

    # ======== Storage Usage ==========#
    "storage_usage_data",
    "storage_usage_system",
    "storage_inodes_usage_data",
    "storage_inodes_usage_system",
    "storage_boot_device",
    "storage_nvme_number",

    # ======== Container Num ==========#
    "docker_n_containers_running",
    "docker_n_containers_exited",

    # ======== cAdvisor ==========#
    "max_storage_used",
    "memory_failed_counter",

    # ======== temperature ==========#
    "gpu_temp",
    "cpu_temp",

    # ======== FDIR Event Flags ======== #
    "fdir_event_flag",

    # ======== User status  ======== #
    "app_uid[0]",
    "obs_id[0]",
    "scp_num[0]",
    "app_uid[1]",
    "obs_id[1]",
    "scp_num[1]",
    "app_uid[2]",
    "obs_id[2]",
    "scp_num[2]",

    # ======== Memory status  ======== #
    "ce_count",
    "ue_count",
]

# ---------------------------------------------------------------------------
# structs
# ---------------------------------------------------------------------------
COMMAND_STRUCT = [
    ("classifier1", ">u1"),
    ("classifier2", ">u1"),
    ("classifier3", ">u1"),
    ("classifier4", ">u1"),
    ("length", ">u4"),
    ("sequenceID", ">u4"),
    ("datatype", ">u1"),
    ("command_id", ">u1"),
    ("response_sequenceID", ">u4"),
]

RESPONSE_STRUCT = [
    ("classifier1", ">u1"),
    ("classifier2", ">u1"),
    ("classifier3", ">u1"),
    ("classifier4", ">u1"),
    ("length", ">u4"),
    ("sequenceID", ">u4"),
    ("datatype", ">u1"),
    ("responseCode", ">u1"),
    ("response_sequenceID", ">u4"),
]
