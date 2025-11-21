#!/usr/bin/python3
# coding: utf-8
# ----------------------------------------------------------------------
# Copyright 2025 Japan Aerospace Exploration Agency (JAXA)
# Licensed under the Apache License, Version 2.0 (see LICENSE for details).
# SPDX-License-Identifier: Apache-2.0
# ----------------------------------------------------------------------
"""
# About
[Control command] Notify Get File
"""
import logging
import os
import shutil
import re

from config.load_config import (
    ER_COMMAND_EXE, DIR_GRAVE, E_OK,
    BaseCommand
)


class InvokeCommand(BaseCommand):
    def check_parameter(self, *args):
        super().check_parameter()
        result = check_parameter(*args)
        return result

    def pre_process(self, paths, delete_file, app_uid=None):
        super().pre_process()
        self.parameter = [{"response_code": ER_COMMAND_EXE}, {"path": paths}]

    def main_process(self, *args):
        super().main_process()
        parameter = invoke_command(*args)
        return parameter


def check_parameter(paths, delete_file, app_uid=None):
    if isinstance(paths, list):
        for path in paths:
            real_path = "/" + path
            if not os.path.exists(real_path):
                return False
    else:
        real_paths = "/" + paths
        if not os.path.exists(real_paths):
            return False
    if delete_file != 0 and delete_file != 1:
        return False
    if not (app_uid in [None, True, False]):
        if not (re.match(r"^0x[0-9a-fA-F]{2}$", app_uid)):
            return False
    return True


def invoke_command(paths, delete_file, app_uid=None):
    logging.info("File %s was retrieved.", paths)
    if delete_file:
        if not (app_uid in [None, True, False]):
            target_dir = DIR_GRAVE + "/exp-" + app_uid[2:]
        else:
            target_dir = DIR_GRAVE
        if not os.path.isdir(target_dir):
            os.mkdir(target_dir)

        if isinstance(paths, list):
            for path in paths:
                real_path = "/" + path
                new_path = shutil.move(real_path, target_dir)
                new_path = new_path.replace("/", "", 1)
                logging.info("File %s  is moved to %s", path, new_path)
        else:
            real_paths = "/" + paths
            new_path = shutil.move(real_paths, target_dir)
            new_path = new_path.replace("/", "", 1)
            logging.info("File %s  is moved to %s", paths, new_path)

    parameter = [{"response_code": E_OK}, {"path": paths}]

    return parameter
