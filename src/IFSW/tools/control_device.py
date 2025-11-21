#!/usr/bin/python3
# coding: utf-8
# ----------------------------------------------------------------------
# Copyright 2025 Japan Aerospace Exploration Agency (JAXA)
# Licensed under the Apache License, Version 2.0 (see LICENSE for details).
# SPDX-License-Identifier: Apache-2.0
# ----------------------------------------------------------------------
"""
# About
[MISSION-OBC] control device

"""
import subprocess
from config.load_config import DEVICE_NAME_INFO


def enable_device(device_id):
    cmd = ["echo", "Powering on device:",
           DEVICE_NAME_INFO[device_id]["storage_device"]]
    result = subprocess.run(cmd, capture_output=True, text=True, check=True)
    return result


def set_boot_device(device_id=None):
    if device_id:
        cmd = ["echo", "Setting boot device to:",
               DEVICE_NAME_INFO[device_id]["storage_device"]]
    else:
        cmd = ["echo", "Setting boot device to: default"]
    result = subprocess.run(cmd,
                            capture_output=True,
                            text=True,
                            check=True)
    return result


def status_device():
    cmd = ["echo", "Current boot device:"]
    result = subprocess.run(cmd,
                            capture_output=True,
                            text=True,
                            check=True)
    return result
