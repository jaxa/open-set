#!/usr/bin/python3
# coding: utf-8
# ----------------------------------------------------------------------
# Copyright 2025 Japan Aerospace Exploration Agency (JAXA)
# Licensed under the Apache License, Version 2.0 (see LICENSE for details).
# SPDX-License-Identifier: Apache-2.0
# ----------------------------------------------------------------------
"""
# About
[Control command] Get App Info
"""
import logging
import subprocess
import re
from config.load_config import (
    ER_COMMAND_EXE, CODE_DOCKER_SERVICE, CODE_ANOTHER_SERVICE,
    E_OK,
    BaseCommand
)
from tools.manage_app import ContainerAppManager, NativeAppManager


class InvokeCommand(BaseCommand):
    def check_parameter(self, *args):
        super().check_parameter()
        result = check_parameter(*args)
        return result

    def pre_process(self, deploy_method):
        super().pre_process()
        self.parameter = [{"response_code": ER_COMMAND_EXE},
                          {"deploy_method": deploy_method},
                          {"all_image": ""}]

    def main_process(self, *args):
        super().main_process()
        parameter = invoke_command(*args)
        return parameter


def check_parameter(deploy_method):
    if not (re.match(r"^0x[0-9a-fA-F]{2}$", deploy_method)):
        return False
    method_code = int(deploy_method, 16)
    if method_code not in [CODE_DOCKER_SERVICE, CODE_ANOTHER_SERVICE]:
        return False
    return True


def invoke_command(deploy_method):
    method_code = int(deploy_method, 16)
    # switch service
    if method_code == CODE_ANOTHER_SERVICE:
        cmd = ["systemctl", "restart", "scfw-node"]
        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode != 0:
            logging.error("Error: %s", result.stderr)
    ContainerApp = ContainerAppManager()
    NativeApp = NativeAppManager()

    docker_image_all = ContainerApp.get_app_info()
    native_app_all = NativeApp.get_app_info()

    loaded_image_all = docker_image_all + "\n" + native_app_all

    parameter = [{"response_code": E_OK},
                 {"deploy_method": deploy_method},
                 {"all_image": loaded_image_all}]

    return parameter
