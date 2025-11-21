#!/usr/bin/python3
# coding: utf-8
# ----------------------------------------------------------------------
# Copyright 2025 Japan Aerospace Exploration Agency (JAXA)
# Licensed under the Apache License, Version 2.0 (see LICENSE for details).
# SPDX-License-Identifier: Apache-2.0
# ----------------------------------------------------------------------
"""
# About
[Control command] RestoreFile
"""
import logging
import os
import subprocess
import json
import time
from config.load_config import (
    ER_COMMAND_EXE, DEVICE_NAME_INFO, DEVICE_SERIAL_NUMBERS,
    DIR_INITIAL_DATA, MOUNT_WAIT_TIME, DIR_INSTALLER,
    REBOOT_SCRIPT, REBOOT_WAIT_TIME, E_OK,
    BaseCommand
)
from tools.control_device import (
    enable_device, set_boot_device, status_device
)


class InvokeCommand(BaseCommand):
    def check_parameter(self, *args):
        super().check_parameter()
        result = check_parameter(*args)
        return result

    def pre_process(self, device_id, installer_list):
        super().pre_process()
        self.parameter = [{"response_code": ER_COMMAND_EXE}]

    def main_process(self, *args):
        super().main_process()
        parameter = invoke_command(*args)
        return parameter


def check_parameter(device_id, installer_list):
    if not (device_id in DEVICE_NAME_INFO.keys()):
        return False
    if not (installer_list in [None, True, False]):
        if not isinstance(installer_list, list):
            return False
    return True


def invoke_command(device_id, installer_list):
    cmd = ["smartctl", "-a", "-j", "/dev/nvme0"]
    result = subprocess.run(cmd,
                            capture_output=True,
                            text=True,
                            check=True)
    dict_json = json.loads(result.stdout)
    serial_number = dict_json['serial_number']
    found = False
    for no in range(len(DEVICE_SERIAL_NUMBERS)):
        if serial_number == DEVICE_SERIAL_NUMBERS[no]:
            if DEVICE_NAME_INFO[device_id]["smartctl"] == f"nvme{no}":
                found = True
                break
    if not found:
        logging.warning(f"Boot device is not {device_id}.")
        parameter = [{"response_code": ER_COMMAND_EXE}]
        return parameter

    if not (installer_list in [None, True, False, []]):
        result = enable_device(device_id)
        logging.info("Power ON the device: "
                     + DEVICE_NAME_INFO[1]["storage_device"])

        if not os.path.isdir(DIR_INITIAL_DATA):
            os.mkdir(DIR_INITIAL_DATA)

        # wait for --enable-sata0 completed
        time.sleep(MOUNT_WAIT_TIME)

        cmd = ["mount",
               "/dev/disk/by-uuid/"
               + DEVICE_NAME_INFO[1]["uuid"],
               DIR_INITIAL_DATA]
        result = subprocess.run(cmd,
                                capture_output=True,
                                text=True,
                                check=True)

        for installer in installer_list:
            logging.info("running the installer: " + installer)
            cmd = ["bash", installer]
            result = subprocess.run(cmd,
                                    cwd=DIR_INITIAL_DATA,
                                    capture_output=True,
                                    text=True,
                                    check=True)

        cmd = ["umount", DIR_INITIAL_DATA]
        result = subprocess.run(cmd,
                                cwd=DIR_INSTALLER,
                                capture_output=True,
                                text=True,
                                check=True)

    result = set_boot_device()
    logging.info("set boot device (default): "
                 + DEVICE_NAME_INFO[device_id]["storage_device"])

    result = status_device()

    # reboot after reboot_wait sec (run in parallel)
    cmd = [REBOOT_SCRIPT, str(REBOOT_WAIT_TIME)]
    logging.info(f"Reboot will start after {REBOOT_WAIT_TIME} sec.")

    logging.info("status_message: " + result.stdout)
    parameter = [{"response_code": E_OK}]

    return parameter
