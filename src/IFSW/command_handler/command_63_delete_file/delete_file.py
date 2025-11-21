#!/usr/bin/python3
# coding: utf-8
# ----------------------------------------------------------------------
# Copyright 2025 Japan Aerospace Exploration Agency (JAXA)
# Licensed under the Apache License, Version 2.0 (see LICENSE for details).
# SPDX-License-Identifier: Apache-2.0
# ----------------------------------------------------------------------
"""
# About
[Control command] Delete File
"""
import logging
import datetime
import os
import re
import subprocess
from config.load_config import (
    ER_COMMAND_EXE, DIR_HOME, DIRNAME_PREFIX_EXP,
    E_OK,
    BaseCommand
)


class InvokeCommand(BaseCommand):
    def check_parameter(self, *args):
        super().check_parameter()
        result = check_parameter(*args)
        return result

    def pre_process(self, target, attr, date=None):
        super().pre_process()
        self.parameter = [{"response_code": ER_COMMAND_EXE},
                          {"target": ""}]

    def main_process(self, *args):
        super().main_process()
        parameter = invoke_command(*args)
        return parameter


def check_parameter(target, attr, date=None):
    attribute_table = {0x00: "file",
                       0x01: "directory",
                       0x02: "docker-image",
                       0x03: "native-app"}
    if not (re.match(r"^0x[0-9a-fA-F]{2}$", attr)):
        return False
    attr_code = int(attr, 16)
    if attr_code not in attribute_table.keys():
        return False

    if not (date in [None, True, False]):
        try:
            datetime.datetime.fromisoformat(date)
        except ValueError:
            return False

    if attr_code == 0x00:
        if not os.path.isfile(target):
            return False
    elif attr_code == 0x01:
        if not os.path.isdir(target):
            return False
    elif attr_code == 0x02:
        cmd = ["docker", "images", "-q", target]
        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode != 0:
            logging.error("Error: %s", result.stderr)
        if result.stdout == "":
            return False
    else:
        app_uid = target.split("-")[1]
        if not (re.match(r"[0-9a-fA-F]{2}$", app_uid)):
            return False
        cmd = ["dpkg", "-s", target]
        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode != 0:
            logging.error("Error: %s", result.stderr)
        if result.stdout == "":
            return False
    return True


def invoke_command(target, attr, date=None):
    attr_code = int(attr, 16)
    if date in [None, True, False]:
        date = "9999-01-01T00:00:00"
    dt = datetime.datetime.fromisoformat(date)
    removed = False
    if attr_code == 0x00:
        timestamp = os.stat(target).st_mtime
        if timestamp < dt.timestamp():
            os.remove(target)
            logging.info("%s is removed.", target)
            removed = True
    elif attr_code == 0x01:
        logging.info("Contents : %s", os.listdir(target))
        for filename in os.listdir(target):
            file = target + "/" + filename
            timestamp = os.stat(file).st_mtime
            if timestamp < dt.timestamp():
                cmd = ["rm", "-rf", file]
                result = subprocess.run(
                    cmd, capture_output=True, text=True)
                if result.returncode != 0:
                    logging.error("Error: %s", result.stderr)
                logging.info("%s is removed.", file)
                if not removed:
                    removed = True
    elif attr_code == 0x02:
        cmd = ["docker", "rmi", target]
        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode != 0:
            logging.error("Error: %s", result.stderr)
        logging.info("Image %s is removed.", target)
        removed = True
    else:
        app_uid = target.split("-")[1]
        cmd = ["sudo",
               "dpkg",
               "-r",
               "--instdir",
               DIR_HOME + DIRNAME_PREFIX_EXP + app_uid,
               target]
        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode != 0:
            logging.error("Error: %s", result.stderr)
        logging.info("Package %s is removed.", target)
        removed = True

    if removed:
        parameter = [{"response_code": E_OK}, {"target": target}]
    else:
        parameter = [{"response_code": E_OK}, {"target": ""}]

    return parameter
