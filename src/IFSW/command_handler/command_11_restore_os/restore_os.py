#!/usr/bin/python3
# coding: utf-8
# ----------------------------------------------------------------------
# Copyright 2025 Japan Aerospace Exploration Agency (JAXA)
# Licensed under the Apache License, Version 2.0 (see LICENSE for details).
# SPDX-License-Identifier: Apache-2.0
# ----------------------------------------------------------------------
"""
# About
[Control command] RestoreOS
"""
import logging
import os
import subprocess
import time
import uptime
import json
from config.load_config import (
    ER_COMMAND_EXE, DEVICE_NAME_INFO, PROGRESS_ID_TABLE,
    PROGRESS_ID_FINISHED, DEVICE_SERIAL_NUMBERS,
    ROOT_ISO, PROGRESS_ID_ROOT, BOOT_ISO,
    PROGRESS_ID_BOOT, DIR_INITIAL_DATA, DD_BLOCK_SIZE,
    DD_UPTIME_TIMEOUT, DIR_MOUNT_RESTORE, ER_TIMEOUT,
    E_OK,
    BaseCommand
)
from tools.control_device import set_boot_device


class InvokeCommand(BaseCommand):
    def check_parameter(self, *args):
        super().check_parameter()
        result = check_parameter(*args)
        return result

    def pre_process(self, device_id, progress_id, progress_bytes):
        super().pre_process()
        self.parameter = [{"response_code": ER_COMMAND_EXE}]

    def main_process(self, *args):
        super().main_process()
        parameter = invoke_command(*args)
        return parameter


def check_parameter(device_id, progress_id, progress_bytes):
    if not (device_id in DEVICE_NAME_INFO.keys()):
        return False
    if not (progress_id in PROGRESS_ID_TABLE.keys()):
        return False
    if isinstance(progress_bytes, int) and progress_bytes >= 0:
        return True
    return False


def invoke_command(device_id, progress_id, progress_bytes):
    cmd = ["df", "-k", "/"]
    result = subprocess.run(cmd, capture_output=True, text=True, check=True)
    if not DEVICE_NAME_INFO[1]["smartctl"] in result.stdout:
        logging.warning("Boot device is not SSD.")
        parameter = [{"response_code": ER_COMMAND_EXE}]
        return parameter

    if progress_id != PROGRESS_ID_FINISHED:
        cmd = ["smartctl", "-a", "-j", "/dev/nvme0"]  # Constantly nvme0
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
            logging.warning(f"Recovery device {device_id} \
                            cannot be recognized.")
            parameter = [{"response_code": ER_COMMAND_EXE}]
            return parameter

    timeout = False
    copied_bytes = 0
    if progress_id != PROGRESS_ID_FINISHED:
        isofiles = [None, ROOT_ISO]
        if progress_id != PROGRESS_ID_ROOT:
            isofiles = [BOOT_ISO, ROOT_ISO]
            progress_id = PROGRESS_ID_BOOT

        for i in range(len(isofiles)):
            isofile = isofiles[i]
            if isofile is None:
                continue
            timeout = False
            cmd = ["dd",
                   "if="
                   + DIR_INITIAL_DATA
                   + "/" + isofile, "of=/dev/"
                   + DEVICE_NAME_INFO[device_id]["partition"][i],
                   "bs="
                   + str(DD_BLOCK_SIZE),
                   "skip=" + str(int(progress_bytes/DD_BLOCK_SIZE)),
                   "status=progress"]
            progress = subprocess.Popen(
                cmd, stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True)

            while progress.poll() is None:
                if uptime.uptime() > DD_UPTIME_TIMEOUT:
                    progress.terminate()
                    report = progress.stdout.read()
                    if report == "":
                        copied_bytes = progress_bytes
                    else:
                        last_report = report.split("\n")[-2]
                        copied_bytes = last_report.split(" ")[0]
                    timeout = True
                    logging.warning(
                        "Timeout occurred while restoring device: %s",
                        DEVICE_NAME_INFO[device_id]["partition"][i] + ".")
                    break
                time.sleep(3)

            if timeout:
                break

            if progress.returncode != 0:
                logging.warning(
                    "dd command failed. stdout/err follows:\n%s",
                    progress.stdout.read())
                parameter = [{"response_code": ER_COMMAND_EXE}]
                return parameter

            progress_bytes = 0
            progress_id += 1  # boot -> root -> finished
            report = progress.stdout.read()
            last_report = report.split("\n")[-2]
            copied_bytes = last_report.split(" ")[0]
            logging.info("now progress_id for restore: " + str(progress_id))

        if not timeout:
            if not os.path.isdir(DIR_MOUNT_RESTORE):
                os.mkdir(DIR_MOUNT_RESTORE)

            cmd = ["mount",
                   "/dev/" + DEVICE_NAME_INFO[device_id]["partition"][1],
                   DIR_MOUNT_RESTORE]
            result = subprocess.run(cmd, capture_output=True,
                                    text=True, check=True)

            cmd = ["cp",
                   DIR_INITIAL_DATA
                   + "/"
                   + DEVICE_NAME_INFO[device_id]["fstab_file"],
                   DIR_MOUNT_RESTORE + "/etc/fstab"]
            result = subprocess.run(cmd,
                                    capture_output=True,
                                    text=True,
                                    check=True)
            logging.info("fstab restored for device: "
                         + DEVICE_NAME_INFO[device_id]["smartctl"])

            cmd = ["umount", DIR_MOUNT_RESTORE]
            result = subprocess.run(cmd,
                                    capture_output=True,
                                    text=True,
                                    check=True)

            os.rmdir(DIR_MOUNT_RESTORE)

    if progress_id == PROGRESS_ID_FINISHED or not timeout:
        result = set_boot_device(device_id)
        logging.info("set boot device to: "
                     + DEVICE_NAME_INFO[device_id]["smartctl"])

    response_code = E_OK
    if timeout:
        response_code = ER_TIMEOUT

    logging.info("progress_id: " + str(progress_id))
    logging.info("progress_bytes: " + str(copied_bytes))
    parameter = [{"response_code": response_code}]

    return parameter
