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
import logging
import subprocess
from config.load_config import E_OK, ER_IR_EXE


def ExecuteIR():
    response_code = E_OK
    try:
        # for CPU
        for cpu_id in range(4):
            cmd = ["cpufreq-set", "-c", str(cpu_id), "-f", "1600000"]
            result = subprocess.run(cmd, capture_output=True, text=True)
            if result.returncode != 0:
                raise Exception("Error: %s", result.stderr)
        logging.info("Reduced CPU clock. Set to 1.6 GHz.")

        # for GPU
        cmd1 = ["echo", "manual"]
        result1 = subprocess.Popen(cmd1, stdout=subprocess.PIPE,
                                   text=True)
        cmd2 = ["tee", "/sys/class/drm/card0/device/\
                power_dpm_force_performance_level"]
        result2 = subprocess.Popen(cmd2, stdin=result1.stdout,
                                   stdout=subprocess.PIPE, text=True)
        cmd1 = ["echo", "0"]
        result1 = subprocess.Popen(cmd1, stdout=subprocess.PIPE, text=True)
        cmd2 = ["tee", "/sys/class/drm/card0/device/pp_dpm_sclk"]
        result2 = subprocess.Popen(cmd2, stdin=result1.stdout,
                                   stdout=subprocess.PIPE, text=True)
        output, error = result2.communicate()
        if result2.returncode != 0:
            raise Exception("Error: %s", error)
        logging.info("Reduced GPU clock. Set to the lowest value.")

    except Exception as e:
        logging.warning("Error: %s", e)
        response_code = ER_IR_EXE
    return response_code
