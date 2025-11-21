#!/usr/bin/python3
# coding: utf-8
# ----------------------------------------------------------------------
# Copyright 2025 Japan Aerospace Exploration Agency (JAXA)
# Licensed under the Apache License, Version 2.0 (see LICENSE for details).
# SPDX-License-Identifier: Apache-2.0
# ----------------------------------------------------------------------
"""
# About
[Control command] PowerOnDevice
"""
import logging
import subprocess
from config.load_config import (
    ER_COMMAND_EXE, DEVICE_NAME_INFO, REBOOT_SCRIPT,
    REBOOT_WAIT_TIME, E_OK,
    BaseCommand
)
from tools.control_device import enable_device


class InvokeCommand(BaseCommand):
    def check_parameter(self, *args):
        super().check_parameter()
        result = check_parameter(*args)
        return result

    def pre_process(self, device_id):
        super().pre_process()
        self.parameter = [{"response_code": ER_COMMAND_EXE}]

    def main_process(self, *args):
        super().main_process()
        parameter = invoke_command(*args)
        return parameter


def check_parameter(device_id):
    if device_id in DEVICE_NAME_INFO.keys():
        return True
    return False


def invoke_command(device_id):
    cmd = ["df", "-k", "/"]
    result = subprocess.run(cmd,
                            capture_output=True,
                            text=True,
                            check=True)
    if not DEVICE_NAME_INFO[1]["smartctl"] in result.stdout:
        logging.warning("Boot device is not SSD.")
        parameter = [{"response_code": ER_COMMAND_EXE}]
        return parameter

    result = enable_device(device_id)
    logging.info("Power ON the device: "
                 + DEVICE_NAME_INFO[device_id]["storage_device"])

    # reboot after reboot_wait sec (run in parallel)
    cmd = [REBOOT_SCRIPT, str(REBOOT_WAIT_TIME)]

    logging.info(f"Reboot will start after {REBOOT_WAIT_TIME} sec.")

    parameter = [{"response_code": E_OK}]

    return parameter
