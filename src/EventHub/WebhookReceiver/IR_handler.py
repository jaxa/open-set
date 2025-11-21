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
[MISSION-OBC] handle IR events
"""
import json
import logging
import os
from config.load_config import (
    E_OK, DB_IFSW_GLOBAL_VARS, DIR_IR_EVENTS, ER_DUPLICATE_ID,
    errmsgTBL, alertTBL)
from tools.execute_events import execute_events
from tools.sqlite_dict import SqliteDict


def IR_handler(alert_data):
    try:
        logging.info("IR Handler Started.")
        logging.info("**************************")
        logging.info("%s is %s.",
                     alert_data["alertname"], alert_data["status"])

        global_db = SqliteDict(DB_IFSW_GLOBAL_VARS)

        if alert_data["status"] == "firing":
            flag = 1 << alertTBL[alert_data["alertname"]]
            global_db.bitwise_or("fdir_event_flag", flag)
        elif alert_data["status"] == "resolved":
            flag = ~(1 << alertTBL[alert_data["alertname"]])
            global_db.bitwise_and("fdir_event_flag", flag)

        logging.info("updated: fdir_event flag = %s",
                     global_db["fdir_event_flag"])
        global_db.close()

        if alert_data["status"] == "resolved":
            return

        summary = json.loads(alert_data["summary"])
        event_dirs = os.listdir(DIR_IR_EVENTS)
        event = [
                event
                for event in event_dirs
                if ("{:02x}".format(summary["IR_ID"]) in event)
            ]
        if len(event) == 0:
            logging.info(
                "IR activity is not needed. \
                    Still be carefull about the system.")
        elif len(event) == 1:
            event_name = event[0].split(".")[0]
            response_code = execute_events(event_name)
            if response_code != E_OK:
                raise Exception(errmsgTBL[response_code])
            logging.info("Successfully executed the IR event.")
        else:
            raise Exception(errmsgTBL[ER_DUPLICATE_ID])

    except Exception as e:
        logging.warning(
            "Exception at IR handler: %s\n******************************", e)

    return
