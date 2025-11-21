#!/usr/bin/python3
# coding: utf-8
# ----------------------------------------------------------------------
# Copyright 2025 Japan Aerospace Exploration Agency (JAXA)
# Licensed under the Apache License, Version 2.0 (see LICENSE for details).
# SPDX-License-Identifier: Apache-2.0
# ----------------------------------------------------------------------
"""
# About
[MISSION-OBC] class and constants

"""
import configparser
import logging
import json
import paho.mqtt.client as mqtt
from tools.mqtt_callbacks import (
    on_connect, on_publish, on_disconnect
)


class BaseCommand:
    def __init__(self, import_path):
        self.parameter = [{"response_code": ER_COMMAND_EXE}]
        self.import_path = import_path

    def check_parameter(self, *args):
        pass

    def pre_process(self):
        logging.info(
            "Command executed : %s", self.import_path.split(".")[-1]
        )

    def perform_process(self, *args):
        try:
            result = self.main_process(*args)
            self.parameter = result
        except Exception as e:
            logging.warning(
                "Exception:\n command: %s\n message: %s",
                self.import_path.split(".")[-1],
                e
            )

    def main_process(self, *args):
        pass

    def post_process(self, command_code):
        client = mqtt.Client()
        client.on_connect = on_connect
        client.on_publish = on_publish
        client.on_disconnect = on_disconnect
        client.connect(LOCALHOST, MQTT_PORT, KEEP_ALIVE)
        client.loop_start()

        status_code = int(command_code) + STATUS_ID_OFFSET
        result = self.parameter
        command_code = "{:#04x}".format(status_code)
        if result is not None:
            content = {"status_code": command_code, "parameter": result}
        else:
            content = {"status_code": command_code, "parameter": {}}

        topic = TOPIC_STATUS_COMMAND
        message = json.dumps(content)
        client.publish(topic, message)
        logging.info(
            "[topic:%s, publish] Status command request issued: %s",
            topic,
            message)

        client.loop_stop()
        client.disconnect()

        response_code = self.parameter[0]["response_code"]
        return response_code


config = configparser.ConfigParser(interpolation=None)

config.read("/opt/open-set/src/IFSW/config/config.ini")

# IDs
STATUS_ID_OFFSET = int(config["IDs"]["STATUS_ID_OFFSET"], 16)
MOBC_ASCII = list(map(lambda x: int(x, 16),
                      config["IDs"]["MOBC_ASCII"].split(",")))
BOBC_ASCII = list(map(lambda x: int(x, 16),
                      config["IDs"]["BOBC_ASCII"].split(",")))
DUMMY_RESPONSE = config["IDs"]["DUMMY_RESPONSE"]

# network configurations
LOCALHOST = config["network_configurations"]["LOCALHOST"]
IP_MISSION_OBC = config["network_configurations"]["IP_MISSION_OBC"]
IP_BUS_OBC = config["network_configurations"]["IP_BUS_OBC"]
CFS_UDP_COMMAND_PORT = int(config["network_configurations"]
                           ["CFS_UDP_COMMAND_PORT"])
CONTROL_COMMAND_PORT = int(config["network_configurations"]
                           ["CONTROL_COMMAND_PORT"])
STATUS_COMMAND_PORT = int(config["network_configurations"]
                          ["STATUS_COMMAND_PORT"])
SHUTDOWN_DELAY_TIME = int(config["network_configurations"]
                          ["SHUTDOWN_DELAY_TIME"])
RETRY_INTERVAL = int(config["network_configurations"]
                     ["RETRY_INTERVAL"])
REBOOT_WAIT_TIME = int(config["network_configurations"]
                       ["REBOOT_WAIT_TIME"])

# pub/sub message broker
MQTT_PORT = int(config["pub_sub_message_broker"]
                ["MQTT_PORT"])
KEEP_ALIVE = int(config["pub_sub_message_broker"]
                 ["KEEP_ALIVE"])
TOPIC_CONTROL_COMMAND = (config["pub_sub_message_broker"]
                         ["TOPIC_CONTROL_COMMAND"])
TOPIC_STATUS_COMMAND = (config["pub_sub_message_broker"]
                        ["TOPIC_STATUS_COMMAND"])
TOPIC_DIR_MONITORING_STATUS = (config["pub_sub_message_broker"]
                               ["TOPIC_DIR_MONITORING_STATUS"])

# commanding
HEADER_SIZE = int(config["commanding"]["HEADER_SIZE"])
HEADER_FORMAT = config["commanding"]["HEADER_FORMAT"]
COM_HANDLER_TIMEOUT = int(config["commanding"]["COM_HANDLER_TIMEOUT"])
MAX_RECEIVE_LENGTH = int(config["commanding"]["MAX_RECEIVE_LENGTH"])
LOG_ENDTIME = int(config["commanding"]["LOG_ENDTIME"])
SEQ_COMMAND_LIST = list(
    map(
        int,
        config["commanding"]["SEQ_COMMAND_LIST"].split(",")
    )
)

# directories
SHUTDOWN_REQUEST_FILE = config["directories"]["SHUTDOWN_REQUEST_FILE"]
DIR_IFSW = config["directories"]["DIR_IFSW"]
DIR_HANDLER_PLUGIN = config["directories"]["DIR_HANDLER_PLUGIN"]
DIR_LOGS = config["directories"]["DIR_LOGS"]
DIR_LOGS_APP = config["directories"]["DIR_LOGS_APP"]
DIR_GRAVE = config["directories"]["DIR_GRAVE"]
DIR_FTP_FILES = config["directories"]["DIR_FTP_FILES"]
DIR_HOME = config["directories"]["DIR_HOME"]
FILE_ID_APP = int(config["directories"]["FILE_ID_APP"], 16)
FILE_ID_MODEL = int(config["directories"]["FILE_ID_MODEL"], 16)
FILE_ID_EXEC = int(config["directories"]["FILE_ID_EXEC"], 16)
FILE_ID_IMAGE = int(config["directories"]["FILE_ID_IMAGE"], 16)
FILE_ID_INPUT = int(config["directories"]["FILE_ID_INPUT"], 16)
DIR_LIST = eval(config["directories"]["DIR_LIST"])
DIR_APPS = config["directories"]["DIR_APPS"]
DIR_IMAGES = config["directories"]["DIR_IMAGES"]
DIR_MISSION = config["directories"]["DIR_MISSION"]
DIR_OTHERS = config["directories"]["DIR_OTHERS"]
DIR_OUTPUT = config["directories"]["DIR_OUTPUT"]
DIR_RESULT_REAL = config["directories"]["DIR_RESULT_REAL"]
DIR_RESULT_ARCH = config["directories"]["DIR_RESULT_ARCH"]
DIR_QUICKCHECK = config["directories"]["DIR_QUICKCHECK"]
DIRNAME_PREFIX_EXP = config["directories"]["DIRNAME_PREFIX_EXP"]
DIRNAME_PREFIX_OBS = config["directories"]["DIRNAME_PREFIX_OBS"]
FILENAME_DOCKER_CONFIG = (config["directories"]
                          ["FILENAME_DOCKER_CONFIG"].split(","))
CONTAINER_NAME_NOT_SET = config["directories"]["CONTAINER_NAME_NOT_SET"]
MAX_REAL_RESULT_SIZE = int(config["directories"]["MAX_REAL_RESULT_SIZE"])
DB_IFSW_GLOBAL_VARS = config["directories"]["DB_IFSW_GLOBAL_VARS"]

# recovery sequence
PROGRESS_ID_START = int(config["recovery_sequence"]["PROGRESS_ID_START"])
PROGRESS_ID_BOOT = int(config["recovery_sequence"]["PROGRESS_ID_BOOT"])
PROGRESS_ID_ROOT = int(config["recovery_sequence"]["PROGRESS_ID_ROOT"])
PROGRESS_ID_FINISHED = int(config["recovery_sequence"]["PROGRESS_ID_FINISHED"])
PROGRESS_ID_TABLE = eval(config["recovery_sequence"]["PROGRESS_ID_TABLE"])
DD_UPTIME_TIMEOUT = int(config["recovery_sequence"]["DD_UPTIME_TIMEOUT"])
DD_BLOCK_SIZE = int(config["recovery_sequence"]["DD_BLOCK_SIZE"])
MOUNT_WAIT_TIME = int(config["recovery_sequence"]["MOUNT_WAIT_TIME"])
DIR_MOUNT_RESTORE = config["recovery_sequence"]["DIR_MOUNT_RESTORE"]
DIR_INITIAL_DATA = config["recovery_sequence"]["DIR_INITIAL_DATA"]
DIR_INSTALLER = config["recovery_sequence"]["DIR_INSTALLER"]
REBOOT_SCRIPT = config["recovery_sequence"]["REBOOT_SCRIPT"]
BOOT_ISO = config["recovery_sequence"]["BOOT_ISO"]
ROOT_ISO = config["recovery_sequence"]["ROOT_ISO"]

# directory monitoring service
DIR_MONITORED = config["directory_monitoring_service"]["DIR_MONITORED"]
DB_FILE = config["directory_monitoring_service"]["DB_FILE"]
DEBUG_MONITOR = (config["directory_monitoring_service"]
                 .getboolean("DEBUG_MONITOR"))

# status monitoring
NUM_STORAGE = int(config["status_monitoring"]["NUM_STORAGE"])
DEVICE_NAME_INFO = eval(config["status_monitoring"]["DEVICE_NAME_INFO"])
DEVICE_SERIAL_NUMBERS = (config["status_monitoring"]
                         ["DEVICE_SERIAL_NUMBERS"].split(","))
BOOT_DEVICE_UNDEFINED = config["status_monitoring"]["BOOT_DEVICE_UNDEFINED"]
URL_PROMETHEUS_QUERY = config["status_monitoring"]["URL_PROMETHEUS_QUERY"]
PROM_QUERY = eval(config["status_monitoring"]["PROM_QUERY"])
URL_TELEGRAF_METRICS = config["status_monitoring"]["URL_TELEGRAF_METRICS"]
NUM_CORES = int(config["status_monitoring"]["NUM_CORES"])
NUM_CPU = int(config["status_monitoring"]["NUM_CPU"])
RECORD_TIME = config["status_monitoring"]["RECORD_TIME"]
RECORD_COMMAND = config["status_monitoring"]["RECORD_COMMAND"]
RECORD_SYSTEM = config["status_monitoring"]["RECORD_SYSTEM"]
RECORD_SERVICE = config["status_monitoring"]["RECORD_SERVICE"]
RECORD_CPU_GPU = config["status_monitoring"]["RECORD_CPU_GPU"]
RECORD_COMM = config["status_monitoring"]["RECORD_COMM"]
RECORD_STORAGE = config["status_monitoring"]["RECORD_STORAGE"]
RECORD_FPGA = config["status_monitoring"]["RECORD_FPGA"]
RECORD_DISK_USAGE = config["status_monitoring"]["RECORD_DISK_USAGE"]
RECORD_CONTAINER = config["status_monitoring"]["RECORD_CONTAINER"]
RECORD_HEALTH = config["status_monitoring"]["RECORD_HEALTH"]
RECORD_FDIR_EVENT = config["status_monitoring"]["RECORD_FDIR_EVENT"]
DEBUG_PERFORMANCE = config["status_monitoring"].getboolean("DEBUG_PERFORMANCE")
TELEGRAF_FIELDS = (config["status_monitoring"]
                   ["TELEGRAF_FIELDS"].replace(" ", "").split(","))

# Container Deploy Method
CODE_DOCKER_SERVICE = int(
    config["Container_Deploy_Method"]["CODE_DOCKER_SERVICE"], 16)
CODE_ANOTHER_SERVICE = int(
    config["Container_Deploy_Method"]["CODE_ANOTHER_SERVICE"], 16)

# Application
NUM_APP_USER = int(config["Application"]["NUM_APP_USER"])

# command response code
E_OK = int(config["command_response_code"]["E_OK"])
ER_UNDEF_ID = int(config["command_response_code"]["ER_UNDEF_ID"])
ER_COMMAND_EXE = int(config["command_response_code"]["ER_COMMAND_EXE"])
ER_TIMEOUT = int(config["command_response_code"]["ER_TIMEOUT"])

# LOG format
LOG_FORMAT = config["LOG_format"]["LOG_FORMAT"]
LOG_DATE_FORMAT = config["LOG_format"]["LOG_DATE_FORMAT"]

# structs
COMMAND_STRUCT = []
command_struct_values = config["structs"]["COMMAND_STRUCT"].split(",")
for i in range(0, len(command_struct_values), 2):
    field_name = command_struct_values[i].strip()
    field_type = command_struct_values[i + 1].strip()
    COMMAND_STRUCT.append((field_name, field_type))

RESPONSE_STRUCT = []
response_struct_values = config["structs"]["RESPONSE_STRUCT"].split(",")
for i in range(0, len(response_struct_values), 2):
    field_name = response_struct_values[i].strip()
    field_type = response_struct_values[i + 1].strip()
    RESPONSE_STRUCT.append((field_name, field_type))
