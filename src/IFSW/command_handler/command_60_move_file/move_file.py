#!/usr/bin/python3
# coding: utf-8
# ----------------------------------------------------------------------
# Copyright 2025 Japan Aerospace Exploration Agency (JAXA)
# Licensed under the Apache License, Version 2.0 (see LICENSE for details).
# SPDX-License-Identifier: Apache-2.0
# ----------------------------------------------------------------------
"""
# About
[Control command] Move File
"""
import logging
import os
import re
import shutil
import subprocess

from config.load_config import (
    ER_COMMAND_EXE, DIR_LIST, DIR_FTP_FILES,
    DIRNAME_PREFIX_EXP, FILE_ID_APP, FILE_ID_MODEL,
    FILE_ID_EXEC, DIRNAME_PREFIX_OBS, DIR_HOME,
    E_OK,
    BaseCommand
)


class InvokeCommand(BaseCommand):
    def check_parameter(self, *args):
        super().check_parameter()
        result = check_parameter(*args)
        return result

    def pre_process(self, filename, attr, app_uid, obs_id=None):
        super().pre_process()
        self.parameter = [{"response_code": ER_COMMAND_EXE},
                          {"app_uid": app_uid},
                          {"file_path": ""}]

    def main_process(self, *args):
        super().main_process()
        parameter = invoke_command(*args)
        return parameter


def check_parameter(filename, attr, app_uid, obs_id=None):
    if not (re.match(r"^0x[0-9a-fA-F]{2}$", attr)):
        return False
    attr_code = int(attr, 16)
    if attr_code not in DIR_LIST.keys():
        return False
    if not (re.match(r"^0x[0-9a-fA-F]{2}$", app_uid)):
        return False
    if not (obs_id in [None, True, False]):
        if not (re.match(r"^0x[0-9a-fA-F]{4}$", obs_id)):
            return False

    exp_dir = DIR_FTP_FILES + DIRNAME_PREFIX_EXP + app_uid[2:].zfill(2)
    if attr_code in [FILE_ID_APP, FILE_ID_MODEL, FILE_ID_EXEC]:
        source_dir = exp_dir + DIR_LIST[attr_code]
    else:
        if not (obs_id in [None, True, False]):
            obs_dir = exp_dir + "/" + DIRNAME_PREFIX_OBS + obs_id[2:].zfill(2)
            source_dir = obs_dir + DIR_LIST[attr_code]
        else:
            return False

    file_path = source_dir + "/" + filename
    if not os.path.exists(file_path):
        return False
    return True


def invoke_command(filename, attr, app_uid, obs_id=None):
    attr_code = int(attr, 16)
    source_exp_dir = (DIR_FTP_FILES
                      + DIRNAME_PREFIX_EXP
                      + app_uid[2:].zfill(2))
    exp_dir = DIR_HOME + DIRNAME_PREFIX_EXP + app_uid[2:].zfill(2)
    if not os.path.isdir(exp_dir):
        os.mkdir(exp_dir)
    if not (obs_id in [None, True, False]):
        source_obs_dir = (source_exp_dir
                          + "/" + DIRNAME_PREFIX_OBS
                          + obs_id[2:].zfill(2))
        obs_dir = exp_dir + "/" + DIRNAME_PREFIX_OBS + obs_id[2:].zfill(2)
        if not os.path.isdir(obs_dir):
            os.mkdir(obs_dir)

    if attr_code in [FILE_ID_APP, FILE_ID_MODEL, FILE_ID_EXEC]:
        source_dir = source_exp_dir + DIR_LIST[attr_code]
        target_dir = exp_dir + DIR_LIST[attr_code]
    else:
        if not (obs_id in [None, True, False]):
            source_dir = source_obs_dir + DIR_LIST[attr_code]
            target_dir = obs_dir + DIR_LIST[attr_code]
        else:
            raise Exception("parameter:obs_id is needed for this type of file")

    file_path = source_dir + "/" + filename
    relative_file_path = file_path.replace("/", "", 1)
    logging.info("File received. Path : %s", relative_file_path)

    if not os.path.isdir(target_dir):
        os.mkdir(target_dir)
    relative_target_dir = target_dir.replace("/", "", 1)
    logging.info("Moving to : %s", relative_target_dir)

    new_path = shutil.move(file_path, target_dir + "/" + filename)

    cmd = ["ls", "-l", new_path]
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        logging.error("Error: %s", result.stderr)
    filestat = result.stdout
    filestat = filestat.replace("/export", "export")
    parameter = [{"response_code": E_OK},
                 {"app_uid": app_uid},
                 {"file_path": filestat}]

    return parameter
