#!/usr/bin/python3
# coding: utf-8
# ----------------------------------------------------------------------
# Copyright 2025 Japan Aerospace Exploration Agency (JAXA)
# Licensed under the Apache License, Version 2.0 (see LICENSE for details).
# SPDX-License-Identifier: Apache-2.0
# ----------------------------------------------------------------------
"""
# About
[Control command] Get Result
"""
import os
import re
from config.load_config import (
    ER_COMMAND_EXE, DIR_HOME, DIRNAME_PREFIX_EXP,
    DIRNAME_PREFIX_OBS, DIR_RESULT_REAL, DIR_RESULT_ARCH,
    E_OK,
    BaseCommand
)
from tools.manage_app import ContainerAppManager, NativeAppManager


class InvokeCommand(BaseCommand):
    def check_parameter(self, *args):
        super().check_parameter()
        result = check_parameter(*args)
        return result

    def pre_process(self, app_uid, obs_id):
        super().pre_process()
        self.parameter = [
            {"response_code": ER_COMMAND_EXE},
            {"app_name": ""},
            {"app_uid": app_uid},
            {"obs_id": obs_id},
            {"real_result": ""},
            {"arch_result": ""},
        ]

    def main_process(self, *args):
        super().main_process()
        parameter = invoke_command(*args)
        return parameter


def check_parameter(app_uid, obs_id):
    if not (re.match(r"^0x[0-9a-fA-F]{2}$", app_uid)):
        return False
    if not (re.match(r"^0x[0-9a-fA-F]{4}$", obs_id)):
        return False
    exp_dir = DIR_HOME + DIRNAME_PREFIX_EXP + app_uid[2:].zfill(2)
    obs_dir = exp_dir + "/" + DIRNAME_PREFIX_OBS + obs_id[2:].zfill(2)
    if not os.path.isdir(obs_dir):
        return False

    # config file must exist
    conf_exist = False
    for config_file in os.listdir(exp_dir):
        if (
            config_file.endswith(".yml")
            or config_file.endswith(".yaml")
            or config_file.endswith(".sh")
        ):
            conf_exist = True
            break
    if not conf_exist:
        return False

    toGround_real = obs_dir + "/" + DIR_RESULT_REAL
    if not os.path.isdir(toGround_real):
        return False
    toGround_arch = obs_dir + "/" + DIR_RESULT_ARCH
    if not os.path.isdir(toGround_arch):
        return False
    arch_filename = ("result_"
                     + DIRNAME_PREFIX_EXP
                     + app_uid[2:].zfill(2)
                     + "_"
                     + DIRNAME_PREFIX_OBS
                     + obs_id[2:].zfill(2)
                     + ".tar.gz")
    toGround_arch = (obs_dir
                     + "/"
                     + DIR_RESULT_ARCH
                     + "/"
                     + arch_filename)
    if not os.path.exists(toGround_arch):
        return False
    return True


def invoke_command(app_uid, obs_id):
    ContainerApp = ContainerAppManager()
    container_app_name, _, _ = ContainerApp.get_result(
        app_uid,
        obs_id)

    NativeApp = NativeAppManager()
    native_app_name, toGround_real, toGround_arch = NativeApp.get_result(
        app_uid,
        obs_id)

    app_name = container_app_name + native_app_name
    toGround_real = toGround_real.replace("/", "", 1)
    toGround_arch = toGround_arch.replace("/", "", 1)
    parameter = [
        {"response_code": E_OK},
        {"app_name": app_name},
        {"app_uid": app_uid},
        {"obs_id": obs_id},
        {"real_result": toGround_real},
        {"arch_result": toGround_arch},
    ]

    return parameter
