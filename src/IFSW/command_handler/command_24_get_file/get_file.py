#!/usr/bin/python3
# coding: utf-8
# ----------------------------------------------------------------------
# Copyright 2025 Japan Aerospace Exploration Agency (JAXA)
# Licensed under the Apache License, Version 2.0 (see LICENSE for details).
# SPDX-License-Identifier: Apache-2.0
# ----------------------------------------------------------------------
"""
# About
[Control command] Get File
"""
import os
from config.load_config import (
    ER_COMMAND_EXE, E_OK,
    BaseCommand
)


class InvokeCommand(BaseCommand):
    def check_parameter(self, *args):
        super().check_parameter()
        result = check_parameter(*args)
        return result

    def pre_process(self, config_file_name):
        super().pre_process()
        self.parameter = [
            {"response_code": ER_COMMAND_EXE},
            {"config_result": ""}
        ]

    def main_process(self, *args):
        super().main_process()
        parameter = invoke_command(*args)
        return parameter


def check_parameter(config_file_name):
    if os.path.exists(config_file_name):
        return True
    return False


def invoke_command(config_file_name):
    if os.path.exists(config_file_name):
        with open(config_file_name, "r") as f:
            config_result = f.read()
    else:
        raise Exception("File not found:" + config_file_name)

    parameter = [
        {"response_code": E_OK},
        {"config_result": config_result}
    ]

    return parameter
