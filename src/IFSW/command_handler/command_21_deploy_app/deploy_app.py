#!/usr/bin/python3
# coding: utf-8
# ----------------------------------------------------------------------
# Copyright 2025 Japan Aerospace Exploration Agency (JAXA)
# Licensed under the Apache License, Version 2.0 (see LICENSE for details).
# SPDX-License-Identifier: Apache-2.0
# ----------------------------------------------------------------------
"""
# About
[Control command] Deploy App
"""
import os
import re
from config.load_config import (
    ER_COMMAND_EXE, CODE_DOCKER_SERVICE, CODE_ANOTHER_SERVICE,
    DIR_HOME, DIRNAME_PREFIX_EXP, E_OK,
    BaseCommand
)
from tools.manage_app import ContainerAppManager, NativeAppManager


class InvokeCommand(BaseCommand):
    def check_parameter(self, *args):
        super().check_parameter()
        result = check_parameter(*args)
        return result

    def pre_process(self, deploy_method, image_file, app_uid):
        super().pre_process()
        self.parameter = [
            {"response_code": ER_COMMAND_EXE},
            {"deploy_method": deploy_method},
            {"image_tag": ""},
            {"app_uid": app_uid},
            {"creation_time": ""},
        ]

    def main_process(self, *args):
        super().main_process()
        parameter = invoke_command(*args)
        return parameter


def check_parameter(deploy_method, image_file, app_uid):
    if not (re.match(r"^0x[0-9a-fA-F]{2}$", deploy_method)):
        return False
    method_code = int(deploy_method, 16)
    # Number 0, 1, 255
    if method_code not in [CODE_DOCKER_SERVICE, CODE_ANOTHER_SERVICE]:
        return False
    if not (re.match(r"^0x[0-9a-fA-F]{2}$", app_uid)):
        return False
    exp_dir = DIR_HOME + DIRNAME_PREFIX_EXP + app_uid[2:].zfill(2)
    target = exp_dir + "/" + image_file
    if not os.path.isfile(target):
        return False
    return True


def invoke_command(deploy_method, image_file, app_uid):
    if image_file.endswith(".tar.gz"):
        ContainerApp = ContainerAppManager()
        image_tag, creation_time = ContainerApp.deploy_app(
            deploy_method,
            image_file,
            app_uid)

    elif image_file.endswith(".deb"):
        NativeApp = NativeAppManager()
        image_tag, creation_time = NativeApp.deploy_app(
            deploy_method,
            image_file,
            app_uid)

    parameter = [
        {"response_code": E_OK},
        {"deploy_method": deploy_method},
        {"image_tag": image_tag},
        {"app_uid": app_uid},
        {"creation_time": creation_time},
    ]

    return parameter
