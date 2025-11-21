#!/usr/bin/python3
# coding: utf-8
#
# Copyright 2025 Japan Aerospace Exploration Agency (JAXA)
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.
#
# SPDX-License-Identifier: Apache-2.0

"""
# About
[MISSION-OBC] constants

"""

import configparser

config = configparser.ConfigParser(interpolation=None)
config.read(
    "/opt/open-set/src/EventHub/WebhookReceiver/config/config.ini"
    )

# Network configurations
LOCALHOST = config["network"]["LOCALHOST"]
MQTT_PORT = int(config["network"]["MQTT_PORT"])
KEEP_ALIVE = int(config["network"]["KEEP_ALIVE"])

# AlertManager
WEBHOOK_PORT = int(config["network"]["WEBHOOK_PORT"])

# IR configurations
DIR_IR_EVENTS = config["IR"]["DIR_IR_EVENTS"]
DB_IFSW_GLOBAL_VARS = config["IR"]["DB_IFSW_GLOBAL_VARS"]

# Alert names and bit positions
alertTBL = {key: int(value) for key, value in config["alertTBL"].items()}

# IR response code
E_OK = int(config["IR_response_code"]["E_OK"].split()[0])
ER_DUPLICATE_ID = int(config["IR_response_code"]["ER_DUPLICATE_ID"].split()[0])
ER_IR_EXE = int(config["IR_response_code"]["ER_IR_EXE"].split()[0])

errmsgTBL = {key: value for key, value in config["errmsgTBL"].items()}

# LOG format
LOG_FORMAT = config["LOG"]["LOG_FORMAT"]
LOG_DATE_FORMAT = config["LOG"]["LOG_DATE_FORMAT"]
