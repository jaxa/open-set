#!/usr/bin/python3
# coding: utf-8
# ----------------------------------------------------------------------
# Copyright 2025 Japan Aerospace Exploration Agency (JAXA)
# Licensed under the Apache License, Version 2.0 (see LICENSE for details).
# SPDX-License-Identifier: Apache-2.0
# ----------------------------------------------------------------------
"""
# About
[Control command] Shutdown Command
"""
import logging
import subprocess
import time
from config.load_config import (
    ER_COMMAND_EXE, SHUTDOWN_DELAY_TIME, E_OK,
    BaseCommand
)


class InvokeCommand(BaseCommand):
    def check_parameter(self, *args):
        super().check_parameter()
        result = check_parameter(*args)
        return result

    def pre_process(self):
        super().pre_process()
        self.parameter = [{"response_code": ER_COMMAND_EXE}]

    def main_process(self, *args):
        super().main_process()
        parameter = invoke_command(*args)
        return parameter


def check_parameter():
    return True


def invoke_command():
    logging.info(
        "Accepted Shutdown command. Start shutdown."
    )
    time.sleep(SHUTDOWN_DELAY_TIME)

    cmd = ["poweroff"]
    result = subprocess.run(cmd)
    if result.returncode != 0:
        logging.error("Error: %s", result.stderr)

    # not wait for AcceptedShutdown command to be sent.
    parameter = [{"response_code": E_OK}]

    return parameter
