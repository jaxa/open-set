#!/usr/bin/python3
# coding: utf-8
# ----------------------------------------------------------------------
# Copyright 2025 Japan Aerospace Exploration Agency (JAXA)
# Licensed under the Apache License, Version 2.0 (see LICENSE for details).
# SPDX-License-Identifier: Apache-2.0
# ----------------------------------------------------------------------
"""
# About
[Control command] Execute Command
"""
import logging
import os
import subprocess
import tarfile
import base64
from datetime import datetime
from config.load_config import (
    ER_COMMAND_EXE, E_OK,
    BaseCommand
)


class InvokeCommand(BaseCommand):
    def check_parameter(self, *args):
        super().check_parameter()
        result = check_parameter(*args)
        return result

    def pre_process(self, shell):
        super().pre_process()
        self.parameter = [{"response_code": ER_COMMAND_EXE},
                          {"path": shell},
                          {"contents": ""}]

    def main_process(self, *args):
        super().main_process()
        parameter = invoke_command(*args)
        return parameter


def check_parameter(shell):
    if shell is None:
        return False
    return True


def invoke_command(shell):
    logging.info("[executed shell command] %s", shell)

    with open("tmp.sh", "w") as f:
        f.write("#!/bin/sh\n")
        f.write(shell)
        f.write("\n")

    result = subprocess.run(
        ["sh", "tmp.sh"], capture_output=True, text=True)
    if result.returncode != 0:
        logging.error("Error: %s", result.stderr)
    logging.info("STDOUT :\n%s", result.stdout)
    os.remove("tmp.sh")

    datetime_now = datetime.now().strftime("%Y%m%d%H%M%S")
    temp_txtfile = f"CMD_{datetime_now}.txt"

    with open(temp_txtfile, "w") as f:
        f.write(result.stdout)
        f.close()

    temp_tarfile = temp_txtfile + ".gz"
    archive = tarfile.open(temp_tarfile, "w:gz")
    archive.add(temp_txtfile)
    archive.close()

    with open(temp_tarfile, "rb") as f:
        byte_data = f.read()
        result_base64 = base64.b64encode(byte_data).decode()
        f.close()

    os.remove(temp_txtfile)
    os.remove(temp_tarfile)

    parameter = [{"response_code": E_OK},
                 {"path": shell},
                 {"contents": result_base64}]

    return parameter
