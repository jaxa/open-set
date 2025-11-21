#!/usr/bin/python3
# coding: utf-8
# ----------------------------------------------------------------------
# Copyright 2025 Japan Aerospace Exploration Agency (JAXA)
# Licensed under the Apache License, Version 2.0 (see LICENSE for details).
# SPDX-License-Identifier: Apache-2.0
# ----------------------------------------------------------------------
"""
# About
[Control command] Get Log
"""
import logging
import re
import os
import datetime
import glob
import tarfile
from config.load_config import (
    ER_COMMAND_EXE, LOG_ENDTIME, DIR_LOGS,
    DB_IFSW_GLOBAL_VARS, E_OK,
    BaseCommand
    )
from tools.sqlite_dict import SqliteDict


class InvokeCommand(BaseCommand):
    def check_parameter(self, *args):
        super().check_parameter()
        result = check_parameter(*args)
        return result

    def pre_process(self, time_id=None):
        super().pre_process()
        self.parameter = [{"response_code": ER_COMMAND_EXE}, {"log_path": ""}]

    def main_process(self, *args):
        super().main_process()
        parameter = invoke_command(*args)
        return parameter


def check_parameter(time_id=None):
    if not (time_id in [None, True, False]):
        try:
            datetime.datetime.strptime(time_id, "%Y-%m-%d")
        except ValueError:
            return False
    return True


def invoke_command(time_id=None):
    services_previous_working_day = ["alert", "check-partitions",
                                     "crit", "emerg",
                                     "err", "finalrd",
                                     "fsck", "kernel",
                                     "rsyslogd", "systemd-fsck",
                                     "systemd-logind", "systemd-modulus-load",
                                     "systemd-networkd", "systemd-resolved",
                                     "systemd-sysctl", "systemd-timesyncd",
                                     "systemd-udevd", "systemd",
                                     "telegraf", "watchdog"]

    targets = []
    today = datetime.datetime.now()
    hour = today.hour
    one_day = datetime.timedelta(days=1)
    previous_day = today - one_day
    previous_day = previous_day.strftime("%Y-%m-%d")

    if time_id == 'None' or time_id is None:
        time_id = today.strftime("%Y-%m-%d")

    # if nowtime is early than LOG_ENDTIME(default is 1:00 AM).
    if (time_id == today.strftime("%Y-%m-%d")) and (hour < LOG_ENDTIME):
        targets += glob.glob(os.path.join(DIR_LOGS, "*" + previous_day + "*"))
        working_day = previous_day
    else:
        working_day = time_id

    for service in services_previous_working_day:
        previous_working_day = find_previous_working_day(service, working_day)
        if previous_working_day is None:
            continue
        targets += glob.glob(
            os.path.join(
                DIR_LOGS, service + "_" + previous_working_day + "*"
            )
        )

    targets += glob.glob(os.path.join(DIR_LOGS, "*" + time_id + "*"))
    targets = list(set(targets))
    global_db = SqliteDict(DB_IFSW_GLOBAL_VARS)
    boot_device = global_db["boot_device"]
    global_db.close()
    logging.info("boot_device=%s", boot_device)
    log_path = DIR_LOGS + "LogInfo_" + time_id + "_" + boot_device + ".tar.gz"
    archive = tarfile.open(log_path, "w:gz")
    for target in targets:
        if not (re.match(r".*LogInfo.*", target)):
            archive.add(target)
    archive.close()
    res_log_path = log_path.replace("/", "", 1)
    parameter = [{"response_code": E_OK}, {"log_path": res_log_path}]

    return parameter


def find_previous_working_day(service, target_date_str):
    target_date = datetime.datetime.strptime(target_date_str, '%Y-%m-%d')
    closest_date = None
    min_diff = float('inf')

    for filename in glob.glob(os.path.join(DIR_LOGS, service + "*")):
        try:
            filename = filename.split('_')[-1]
            date_str = filename.split('.')[0]
            log_date = datetime.datetime.strptime(date_str, '%Y-%m-%d')
            diff = (target_date - log_date).days
            if 0 < diff < min_diff:
                min_diff = diff
                closest_date = log_date
        except ValueError:
            continue

    return closest_date.strftime('%Y-%m-%d') if closest_date else None
