#!/usr/bin/python3
# coding: utf-8
# ----------------------------------------------------------------------
# Copyright 2025 Japan Aerospace Exploration Agency (JAXA)
# Licensed under the Apache License, Version 2.0 (see LICENSE for details).
# SPDX-License-Identifier: Apache-2.0
# ----------------------------------------------------------------------
"""
# About
[Control command] Get Telemetry
"""
import binascii
import logging
import struct
import subprocess
import numpy as np
import time
import requests
import re

from config.load_config import (
    ER_COMMAND_EXE, TELEGRAF_FIELDS, SHUTDOWN_REQUEST_FILE, NUM_STORAGE,
    DEVICE_NAME_INFO, NUM_CPU, DEVICE_SERIAL_NUMBERS,
    DB_IFSW_GLOBAL_VARS, URL_TELEGRAF_METRICS, PROM_QUERY,
    URL_PROMETHEUS_QUERY, E_OK,
    BaseCommand
)
from tools.sqlite_dict import SqliteDict


UINT8_NAN = np.uint8(0xFF)
UINT16_NAN = np.uint16(0xFFFF)
UINT32_NAN = np.uint32(0xFFFFFFFF)
FLOAT16_NAN = np.float16(
    struct.unpack(">e", binascii.unhexlify("7E00"))[0]
)
# hex → float16: NAN (0x7c01 or higher) is
# converted to 0x7E00 / 0xFE00 by itself.


class InvokeCommand(BaseCommand):
    def check_parameter(self, *args):
        super().check_parameter()
        result = check_parameter()
        return result

    def pre_process(self):
        super().pre_process()
        self.parameter = [{"response_code": ER_COMMAND_EXE}, {"data": []}]

    def main_process(self, *args):
        super().main_process()
        parameter = invoke_command()
        return parameter


class TelemetryMsgAggregator:
    def __init__(self):
        self.status_data = initialize_status_data()
        self.metrics_data = {field: [] for field in TELEGRAF_FIELDS}

    def parse_metric(self, metrics_text):
        for line in metrics_text.splitlines():
            match = re.search("^#", line)
            if match:
                continue

            metric_pattern = r"^(\w+)\{(.*)\} (.*)$"

            # parse a given metric
            match = re.match(metric_pattern, line)
            if match is None:
                continue
            name = match.group(1)
            dicts = match.group(2)
            value = match.group(3)

            if name not in TELEGRAF_FIELDS:
                continue
            self.metrics_data[name].append({"dicts": dicts, "value": value})

    def compose_telemetry_msg(self):
        BaseTelemetry = BaseTelemetryMsgHandler(
            self.status_data, self.metrics_data)
        for telemetry in self.status_data.keys():
            BaseTelemetry.update_status(telemetry)

        SpecificTelemetryMsgHandler = [
            ShutdownRequest(self.status_data, self.metrics_data),
            RamFree(self.status_data, self.metrics_data),
            TCPReceivedPacket(self.status_data, self.metrics_data),
            TCPSentPacket(self.status_data, self.metrics_data),
            StorageTelemetries(self.status_data, self.metrics_data),
            CPULoadRatio(self.status_data, self.metrics_data),
            CPUFrequency(self.status_data, self.metrics_data),
            GPUVramUsage(self.status_data, self.metrics_data),
            GPUGTTUsage(self.status_data, self.metrics_data),
            Throughput(self.status_data, self.metrics_data),
            StorageUsage(self.status_data, self.metrics_data),
            StorageInodesUsage(self.status_data, self.metrics_data),
            StorageBootDevice(self.status_data, self.metrics_data),
            StorageNVMeNumber(self.status_data, self.metrics_data),
            CPUTemperature(self.status_data, self.metrics_data),
        ]
        for SpecificTelemetry in SpecificTelemetryMsgHandler:
            SpecificTelemetry.update_status()

    def ret_struct(self):
        status_data = [
            # ======== Time ==========#
            self.status_data["unix_time"],
            # ======== Command Response ==========#
            self.status_data["command_counter"],
            self.status_data["reject_counter"],
            self.status_data["last_command_code"],
            self.status_data["last_reject_command_code"],
            self.status_data["reject_code"],
            self.status_data["client_status_command_counter"],
            self.status_data["client_status_reject_command_counter"],
            self.status_data["client_status_last_command_code"],
            self.status_data["client_status_last_reject_command_code"],
            # ======== System Status ==========#
            self.status_data["shutdown_request"],
            self.status_data["dmesg_length"],
            self.status_data["dmesg_error"],
            self.status_data["syslog_error"],
            self.status_data["system_uptime"],
            # ======== Service Status,=========#
            self.status_data["service_stat"],
            self.status_data["status_failed_num"],
            # ======== CPU/GPU Status,=========#
            self.status_data["cpu_load_ratio"],
            self.status_data["cpu_frequency"],
            self.status_data["processes_running"],
            self.status_data["ram_free"],
            self.status_data["amd_rocm_smi_utilization_gpu"],
            self.status_data["amd_rocm_smi_clocks_current_memory"],
            self.status_data["amd_rocm_smi_clocks_current_sm"],
            self.status_data["gpu_vram_usage"],
            self.status_data["gpu_gtt_usage"],
            # ======== Communication,=========#
            self.status_data["throughput"],
            self.status_data["tcp_received_packet"],
            self.status_data["tcp_sent_packet"],
            self.status_data["net_err_in"],
            self.status_data["net_err_out"],
            self.status_data["net_drop_in"],
            self.status_data["net_drop_out"],
            # ======== Storages Status,=========#
            self.status_data["storage_temperature"][0],
            self.status_data["storage_power_on_hours"][0],
            self.status_data["storage_power_cycle_count"][0],
            self.status_data["storage_error_information_log_entries"][0],
            self.status_data["storage_available_spare"][0],
            self.status_data["storage_critical_warning"][0],
            self.status_data["storage_percentage_used"][0],
            self.status_data["storage_unsafe_shutdowns"][0],
            self.status_data["storage_media_and_data_integrity_errors"][0],
            self.status_data["storage_raw_read_error_rate"][0],
            self.status_data["storage_reallocated_sector_ct"][0],
            self.status_data["storage_hardware_ecc_recovered"][0],
            self.status_data["storage_reallocated_event_count"][0],
            self.status_data["storage_offline_uncorrectable"][0],
            self.status_data["storage_udma_crc_error_count"][0],
            self.status_data["storage_temperature"][1],
            self.status_data["storage_power_on_hours"][1],
            self.status_data["storage_power_cycle_count"][1],
            self.status_data["storage_error_information_log_entries"][1],
            self.status_data["storage_available_spare"][1],
            self.status_data["storage_critical_warning"][1],
            self.status_data["storage_percentage_used"][1],
            self.status_data["storage_unsafe_shutdowns"][1],
            self.status_data["storage_media_and_data_integrity_errors"][1],
            self.status_data["storage_raw_read_error_rate"][1],
            self.status_data["storage_reallocated_sector_ct"][1],
            self.status_data["storage_hardware_ecc_recovered"][1],
            self.status_data["storage_reallocated_event_count"][1],
            self.status_data["storage_offline_uncorrectable"][1],
            self.status_data["storage_udma_crc_error_count"][1],
            self.status_data["storage_temperature"][2],
            self.status_data["storage_power_on_hours"][2],
            self.status_data["storage_power_cycle_count"][2],
            self.status_data["storage_error_information_log_entries"][2],
            self.status_data["storage_available_spare"][2],
            self.status_data["storage_critical_warning"][2],
            self.status_data["storage_percentage_used"][2],
            self.status_data["storage_unsafe_shutdowns"][2],
            self.status_data["storage_media_and_data_integrity_errors"][2],
            self.status_data["storage_raw_read_error_rate"][2],
            self.status_data["storage_reallocated_sector_ct"][2],
            self.status_data["storage_hardware_ecc_recovered"][2],
            self.status_data["storage_reallocated_event_count"][2],
            self.status_data["storage_offline_uncorrectable"][2],
            self.status_data["storage_udma_crc_error_count"][2],

            # ======== Storage Usage,=========#
            self.status_data["storage_usage_data"],
            self.status_data["storage_usage_system"],
            self.status_data["storage_inodes_usage_data"],
            self.status_data["storage_inodes_usage_system"],
            self.status_data["storage_boot_device"],
            self.status_data["storage_nvme_number"],
            # ======== Container Num,=========#
            self.status_data["docker_n_containers_running"],
            self.status_data["docker_n_containers_exited"],
            # ======== cAdvisor ==========#
            self.status_data["max_storage_used"],
            self.status_data["memory_failed_counter"],
            # ======== temperature ==========#
            self.status_data["gpu_temp"],
            self.status_data["cpu_temp"],
            # ======== FDIR Event Flags ======== #
            self.status_data["fdir_event_flag"],
            # ======== User status  ======== #
            self.status_data["app_uid"][0],
            self.status_data["obs_id"][0],
            self.status_data["scp_num"][0],
            self.status_data["app_uid"][1],
            self.status_data["obs_id"][1],
            self.status_data["scp_num"][1],
            self.status_data["app_uid"][2],
            self.status_data["obs_id"][2],
            self.status_data["scp_num"][2],
            # ======== Memory status  ======== #
            self.status_data["ce_count"],
            self.status_data["ue_count"],
        ]
        # to use unsupported types for json.dumps(), convert to int
        for i in range(len(status_data)):
            if isinstance(status_data[i],
                          (np.uint8, np.uint16, np.uint32, np.int64)):
                status_data[i] = int(status_data[i])
            if isinstance(status_data[i], np.float16):
                status_data[i] = float(status_data[i])

        return status_data


class BaseTelemetryMsgHandler:
    def __init__(self, status_dict, metrics_dict):
        self.status_dict = status_dict
        self.metrics_dict = metrics_dict

    def update_status(self, status):
        if status in self.status_dict and status in self.metrics_dict:
            try:
                if len(self.metrics_dict[status]) == 1:
                    var_type = type(self.status_dict[status])
                    raw_value = float(self.metrics_dict[status][0]["value"])
                    if var_type == np.uint8:
                        processed_value = np.clip(raw_value, 0, 255)
                    else:
                        processed_value = raw_value
                    self.status_dict[status] = var_type(processed_value)
            except Exception as e:
                logging.warning("Exception occurred when reading metrics %s. \n%s", status, e)

class ShutdownRequest(BaseTelemetryMsgHandler):
    def update_status(self):
        status = "shutdown_request"
        var_type = type(self.status_dict[status])
        try:
            cmd = ["cat", SHUTDOWN_REQUEST_FILE]
            result = subprocess.run(cmd, capture_output=True, text=True)
            if result.returncode != 0:
                logging.warning("Error: %s", result.stderr)
            logging.debug("read %s : %s", SHUTDOWN_REQUEST_FILE, result.stdout)
            mode = result.stdout.splitlines()[0].split(' ')[-1]
            self.status_dict[status] = var_type(int(mode))
        except Exception as e:
            logging.warning("Exception occurred when reading shutdown_request module. \n%s", e)
            self.status_dict[status] = 0x40


class RamFree(BaseTelemetryMsgHandler):
    def update_status(self):
        status = "ram_free"
        try:
            var_type = type(self.status_dict[status])
            value = self.metrics_dict["mem_available"][0]["value"]
            self.status_dict[status] = var_type(
                float(value) / (1024*1024))  # [MB]
        except Exception as e:
            logging.warning("Exception occurred when updating ram_free. \
                            \n%s", e)


class TCPReceivedPacket(BaseTelemetryMsgHandler):
    def update_status(self):
        status = "tcp_received_packet"
        try:
            var_type = type(self.status_dict[status])
            value = self.metrics_dict["net_bytes_recv"][0]["value"]
            self.status_dict[status] = var_type(float(value)/1000000)
        except Exception as e:
            logging.warning("Exception occurred when updating \
                            tcp_received_packet. \n%s", e)


class TCPSentPacket(BaseTelemetryMsgHandler):
    def update_status(self):
        status = "tcp_sent_packet"
        try:
            var_type = type(self.status_dict[status])
            value = self.metrics_dict["net_bytes_sent"][0]["value"]
            self.status_dict[status] = var_type(float(value)/1000000)
        except Exception as e:
            logging.warning("Exception occurred when updating \
                            tcp_sent_packet. \n%s", e)


class StorageTelemetries(BaseTelemetryMsgHandler):
    def update_status(self):
        status_to_metrics = {
            "storage_temperature":
            "smart_temperature",
            "storage_power_on_hours":
            "smart_power_on_hours",
            "storage_power_cycle_count":
            "smart_power_cycle_count",
            "storage_error_information_log_entries":
            "smart_error_information_log_entries",
            "storage_available_spare":
            "smart_available_spare",
            "storage_critical_warning":
            "smart_critical_warning",
            "storage_percentage_used":
            "smart_percentage_used",
            "storage_unsafe_shutdowns":
            "smart_unsafe_shutdowns",
            "storage_media_and_data_integrity_errors":
            "smart_media_and_data_integrity_errors",
            "storage_raw_read_error_rate":
            "smart_raw_read_error_rate",
            "storage_reallocated_sector_ct":
            "smart_reallocated_sector_ct",
            "storage_hardware_ecc_recovered":
            "smart_hardware_ecc_recovered",
            "storage_reallocated_event_count":
            "smart_reallocated_event_count",
            "storage_offline_uncorrectable":
            "smart_offline_uncorrectable",
            "storage_udma_crc_error_count":
            "smart_udma_crc_error_count",
        }
        try:
            for status in status_to_metrics.keys():
                metric = status_to_metrics[status]
                for id in range(NUM_STORAGE):
                    var_type = type(self.status_dict[status][id])
                    for i in range(len(self.metrics_dict[metric])):
                        dicts = self.metrics_dict[metric][i]["dicts"]
                        value = self.metrics_dict[metric][i]["value"]

                        for dict in dicts.split(","):
                            if (
                                dict == "device=\""
                                + DEVICE_NAME_INFO[id]["smartctl"]
                                + "\""
                            ):
                                self.status_dict[status][id] \
                                    = var_type(float(value))
                                break
        except Exception as e:
            logging.warning("Exception occurred when updating \
                            storage_telemetries. \n%s", e)


class CPULoadRatio(BaseTelemetryMsgHandler):
    def update_status(self):
        status = "cpu_load_ratio"
        try:
            var_type = type(self.status_dict[status])
            dicts = self.metrics_dict["cpu_usage_user"][0]["dicts"]
            value = self.metrics_dict["cpu_usage_user"][0]["value"]
            for dict in dicts.split(","):
                if dict == "cpu=\"cpu-total\"":
                    self.status_dict[status] = var_type(float(value))
                    break
        except Exception as e:
            logging.warning("Exception occurred when updating \
                            cpu_load_ratio. \n%s", e)


class CPUFrequency(BaseTelemetryMsgHandler):
    def update_status(self):
        status = "cpu_frequency"
        try:
            var_type = type(self.status_dict[status])
            value = self.metrics_dict["linux_cpu_scaling_cur_freq"][0]["value"]
            freq = float(value)
            self.status_dict[status] = var_type(
                                        self.status_dict[status]
                                        + freq / (1000*NUM_CPU))  # kHz -> MHz
        except Exception as e:
            logging.warning("Exception occurred when \
                            updating cpu_frequency. \n%s", e)


class GPUVramUsage(BaseTelemetryMsgHandler):
    def update_status(self):
        status = "gpu_vram_usage"
        try:
            var_type = type(self.status_dict[status])
            value_used = self.metrics_dict["gpu_vram_used"][0]["value"]
            value_total = self.metrics_dict["gpu_vram_total"][0]["value"]
            self.status_dict[status] = var_type(
                100*float(value_used)/float(value_total))
        except Exception as e:
            logging.warning("Exception occurred when \
                            updating gpu_vram_usage. \n%s", e)


class GPUGTTUsage(BaseTelemetryMsgHandler):
    def update_status(self):
        status = "gpu_gtt_usage"
        try:
            var_type = type(self.status_dict[status])
            value_used = self.metrics_dict["gpu_gtt_used"][0]["value"]
            value_total = self.metrics_dict["gpu_gtt_total"][0]["value"]
            self.status_dict[status] = var_type(
                100*float(value_used)/float(value_total))
        except Exception as e:
            logging.warning("Exception occurred when \
                            updating gpu_gtt_usage. \n%s", e)


class Throughput(BaseTelemetryMsgHandler):
    def update_status(self):
        status = "throughput"
        try:
            var_type = type(self.status_dict[status])
            value = self.metrics_dict["net_packets_throughput"][0]["value"]
            self.status_dict[status] = var_type(float(value)/1000000)
        except Exception as e:
            logging.warning("Exception occurred when \
                            updating throughput. \n%s", e)


class StorageUsage(BaseTelemetryMsgHandler):
    def update_status(self):
        status_data = "storage_usage_data"
        status_system = "storage_usage_system"
        try:
            var_type = type(self.status_dict[status_data])
            for i in range(len(self.metrics_dict["disk_used_percent"])):
                dicts = self.metrics_dict["disk_used_percent"][i]["dicts"]
                value = self.metrics_dict["disk_used_percent"][i]["value"]

                for dict in dicts.split(","):
                    if dict == "path=\"/export/home\"":
                        self.status_dict[status_data] = var_type(
                            float(value))
                        break
                    elif dict == "path=\"/\"":
                        self.status_dict[status_system] = var_type(
                            float(value))
                        break
        except Exception as e:
            logging.warning("Exception occurred when \
                            updating storage_usage. \n%s", e)


class StorageInodesUsage(BaseTelemetryMsgHandler):
    def update_status(self):
        status_data = "storage_inodes_usage_data"
        status_system = "storage_inodes_usage_system"
        try:
            var_type = type(self.status_dict[status_data])
            for i in range(len(self.metrics_dict["disk_inodes_used_percent"])):
                dicts = (
                    self.metrics_dict["disk_inodes_used_percent"]
                    [i]["dicts"]
                )
                value = (
                    self.metrics_dict["disk_inodes_used_percent"]
                    [i]["value"]
                )
                for dict in dicts.split(","):
                    if dict == "path=\"/export/home\"":
                        self.status_dict[status_data] = var_type(
                            float(value))
                        break
                    elif dict == "path=\"/\"":
                        self.status_dict[status_system] = var_type(
                            float(value))
                        break
        except Exception as e:
            logging.warning("Exception occurred when \
                            updating storage_inodes_usage. \n%s", e)


class StorageBootDevice(BaseTelemetryMsgHandler):
    def update_status(self):
        status = "storage_boot_device"
        try:
            var_type = type(self.status_dict[status])
            dicts = self.metrics_dict["smart_boot_device"][0]["dicts"]
            value = var_type(0xFF)

            found = False
            for dict in dicts.split(","):
                for id in range(NUM_STORAGE):
                    if (
                        dict == "device=\""
                        + DEVICE_NAME_INFO[id]["smartctl"]
                        + "\""
                    ):
                        global_db = SqliteDict(DB_IFSW_GLOBAL_VARS)
                        global_db["boot_device"] = (DEVICE_NAME_INFO[id]
                                                    ["smartctl"])
                        global_db.close()
                        value = id
                        found = True
                        break
                if found:
                    break
            self.status_dict[status] = value
        except Exception as e:
            logging.warning("Exception occurred when \
                            updating storage_boot_device. \n%s", e)


class StorageNVMeNumber(BaseTelemetryMsgHandler):
    def update_status(self):
        status = "storage_nvme_number"
        try:
            var_type = type(self.status_dict[status])
            dicts = self.metrics_dict["smart_serial_number"][0]["dicts"]
            value = var_type(0xFF)

            found = False
            for dict in dicts.split(","):
                for no in range(len(DEVICE_SERIAL_NUMBERS)):
                    if (
                        dict == "serial_number=\""
                        + DEVICE_SERIAL_NUMBERS[no]
                        + "\""
                    ):
                        global_db = SqliteDict(DB_IFSW_GLOBAL_VARS)
                        global_db["nvme_number"] = no
                        global_db.close()
                        value = no
                        found = True
                        break
                if found:
                    break
            self.status_dict[status] = value
        except Exception as e:
            logging.warning("Exception occurred when \
                            updating storage_nvme_number. \n%s", e)

class CPUTemperature(BaseTelemetryMsgHandler):
    def update_status(self):
        status = "cpu_temp"
        try:
            var_type = type(self.status_dict[status])
            value = self.metrics_dict["sensors_temp_input"][0]["value"]
            self.status_dict[status] = var_type(float(value)) 
        except Exception as e:
            logging.warning("Exception occurred when updating cpu_temp. \
                            \n%s", e)

def initialize_status_data():
    global_db = SqliteDict(DB_IFSW_GLOBAL_VARS)

    telemetry_initial_values = {
        # ======== Time ==========#
        "unix_time": np.uint32(time.time()),

        # ======== Command Response ==========#
        "command_counter":
        np.uint8(global_db["command_counter"] % 256),
        "reject_counter":
        np.uint8(global_db["command_reject_counter"] % 256),
        "last_command_code":
        np.uint8(global_db["last_command_code"]),
        "last_reject_command_code":
        np.uint8(global_db["last_reject_command_code"]),
        "reject_code":
        np.uint8(global_db["command_response_code"]),
        "client_status_command_counter":
        np.uint8(global_db["status_command_counter"] % 256),
        "client_status_reject_command_counter":
        np.uint8(global_db["status_command_reject_counter"] % 256),
        "client_status_last_command_code":
        np.uint8(global_db["status_last_command_code"]),
        "client_status_last_reject_command_code":
        np.uint8(global_db["status_last_reject_command_code"]),
        # ======== System Status ==========#
        "shutdown_request": UINT8_NAN,
        "dmesg_length": UINT16_NAN,
        "dmesg_error": UINT16_NAN,
        "syslog_error": UINT16_NAN,
        "system_uptime": UINT32_NAN,

        # ======== Service Status ==========#
        "service_stat": np.uint32(0),
        "status_failed_num": UINT8_NAN,

        # ======== CPU/GPU Status ==========#
        "cpu_load_ratio": UINT8_NAN,
        "cpu_frequency": np.uint16(0),
        "processes_running": UINT16_NAN,
        "ram_free": UINT16_NAN,
        "amd_rocm_smi_utilization_gpu": UINT8_NAN,
        "amd_rocm_smi_clocks_current_memory": FLOAT16_NAN,
        "amd_rocm_smi_clocks_current_sm": FLOAT16_NAN,
        "gpu_vram_usage": UINT8_NAN,
        "gpu_gtt_usage": UINT8_NAN,

        # ======== Communication ==========#
        "throughput": FLOAT16_NAN,
        "tcp_received_packet": UINT16_NAN,
        "tcp_sent_packet": UINT16_NAN,
        "net_err_in": np.uint8(0),
        "net_err_out": np.uint8(0),
        "net_drop_in": np.uint8(0),
        "net_drop_out": np.uint8(0),

        # ======== Storages Status ==========#
        "storage_temperature": [FLOAT16_NAN] * NUM_STORAGE,
        "storage_power_on_hours": [UINT32_NAN] * NUM_STORAGE,
        "storage_power_cycle_count": [UINT32_NAN] * NUM_STORAGE,
        "storage_error_information_log_entries": [UINT8_NAN] * NUM_STORAGE,
        "storage_available_spare": [UINT8_NAN] * NUM_STORAGE,
        "storage_critical_warning": [UINT8_NAN] * NUM_STORAGE,
        "storage_percentage_used": [UINT8_NAN] * NUM_STORAGE,
        "storage_unsafe_shutdowns": [UINT16_NAN] * NUM_STORAGE,
        "storage_media_and_data_integrity_errors": [UINT8_NAN] * NUM_STORAGE,
        "storage_raw_read_error_rate": [UINT8_NAN] * NUM_STORAGE,
        "storage_reallocated_sector_ct": [UINT8_NAN] * NUM_STORAGE,
        "storage_hardware_ecc_recovered": [UINT8_NAN] * NUM_STORAGE,
        "storage_reallocated_event_count": [UINT8_NAN] * NUM_STORAGE,
        "storage_offline_uncorrectable": [UINT8_NAN] * NUM_STORAGE,
        "storage_udma_crc_error_count": [UINT8_NAN] * NUM_STORAGE,

        # ======== Storage Usage ==========#
        "storage_usage_data": UINT8_NAN,
        "storage_usage_system": UINT8_NAN,
        "storage_inodes_usage_data": UINT8_NAN,
        "storage_inodes_usage_system": UINT8_NAN,
        "storage_boot_device": UINT8_NAN,
        "storage_nvme_number": UINT8_NAN,

        # ======== Container Num ==========#
        "docker_n_containers_running": UINT8_NAN,
        "docker_n_containers_exited": UINT8_NAN,

        # ======== cAdvisor ==========#
        "max_storage_used": np.uint8(0),
        "memory_failed_counter": np.uint8(0),

        # ======== temperature ==========#
        "gpu_temp": FLOAT16_NAN,
        "cpu_temp": FLOAT16_NAN,

        # ======== FDIR Event Flags ======== #
        "fdir_event_flag": np.uint16(global_db["fdir_event_flag"]),

        # ======== User status  ======== #
        "app_uid": list(np.uint8(global_db["app_uid"])),
        "obs_id": list(np.uint16(global_db["obs_id"])),
        "scp_num": list(np.uint8(global_db["scp_num"])),

        # ======== Memory status  ======== #
        "ce_count": np.uint8(0),
        "ue_count": np.uint8(0),
    }

    global_db.close()
    return telemetry_initial_values


def invoke_command():
    status_data = []
    metrics_telegraf = ''
    try:
        metrics_telegraf = requests.get(URL_TELEGRAF_METRICS)
        metrics_telegraf = metrics_telegraf.text
    except Exception as e:
        logging.warning("Error: %s", e)

    metrics_cadvisor = ''
    for metrics in PROM_QUERY.keys():
        query = PROM_QUERY[metrics]
        try:
            response = requests.get(URL_PROMETHEUS_QUERY,
                                    params={'query': query})
            data = response.json()
        except Exception as e:
            logging.warning(
                "Prometheus query to cAdvisor is failed: %s", query)
            logging.warning("Error: %s", e)
            continue
        if data['status'] == 'success':
            for result in data['data']['result']:
                timestamp, value = result['value']
                metrics_cadvisor = (
                    metrics_cadvisor
                    + "\n" + f"{metrics}{{}} {value}"
                )

    metrics_text = metrics_telegraf + metrics_cadvisor

    telemetry = TelemetryMsgAggregator()

    telemetry.parse_metric(metrics_text)

    telemetry.compose_telemetry_msg()

    status_data = telemetry.ret_struct()

    parameter = [{"response_code": E_OK}, {"data": status_data}]

    return parameter


def check_parameter():
    return True
