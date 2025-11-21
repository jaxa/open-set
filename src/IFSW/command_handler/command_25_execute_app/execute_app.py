#!/usr/bin/python3
# coding: utf-8
# ----------------------------------------------------------------------
# Copyright 2025 Japan Aerospace Exploration Agency (JAXA)
# Licensed under the Apache License, Version 2.0 (see LICENSE for details).
# SPDX-License-Identifier: Apache-2.0
# ----------------------------------------------------------------------
"""
# About
[Control command] Execcute App
"""
import logging
import os
import subprocess
import datetime
import re
import tarfile
from config.load_config import (
    ER_COMMAND_EXE, CODE_DOCKER_SERVICE, DIR_HOME,
    DIRNAME_PREFIX_EXP, DIRNAME_PREFIX_OBS,
    DIR_OUTPUT, DIR_QUICKCHECK, DIR_RESULT_REAL,
    DIR_RESULT_ARCH, DB_IFSW_GLOBAL_VARS, NUM_APP_USER,
    MAX_REAL_RESULT_SIZE, ER_UNDEF_ID, DIR_LOGS_APP,
    E_OK,
    BaseCommand
)
from tools.sqlite_dict import SqliteDict
from tools.manage_app import ContainerAppManager, NativeAppManager


class InvokeCommand(BaseCommand):
    def check_parameter(self, *args):
        super().check_parameter()
        result = check_parameter(*args)
        return result

    def pre_process(self, deploy_method, app_uid, obs_id):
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


def check_parameter(deploy_method, app_uid, obs_id):
    if not (re.match(r"^0x[0-9a-fA-F]{2}$", deploy_method)):
        return False
    method_code = int(deploy_method, 16)
    # Number 0: Constant
    if method_code != CODE_DOCKER_SERVICE:
        return False
    if not (re.match(r"^0x[0-9a-fA-F]{2}$", app_uid)):
        return False
    if not (re.match(r"^0x[0-9a-fA-F]{4}$", obs_id)):
        return False
    exp_dir = DIR_HOME + DIRNAME_PREFIX_EXP + app_uid[2:].zfill(2)
    obs_dir = exp_dir + "/" + DIRNAME_PREFIX_OBS + obs_id[2:].zfill(2)
    if not os.path.isdir(obs_dir):
        return False
    for config_file in os.listdir(exp_dir):
        if (
            config_file.endswith(".yml") or
            config_file.endswith(".yaml") or
            config_file.endswith(".sh")
        ):
            return True
    return False


def invoke_command(deploy_method, app_uid, obs_id):
    exp_dir = DIR_HOME + DIRNAME_PREFIX_EXP + app_uid[2:].zfill(2)
    obs_dir = exp_dir + "/" + DIRNAME_PREFIX_OBS + obs_id[2:].zfill(2)
    logging.info("Starting app at %s ...", obs_dir)
    exe_files = []
    file_list = os.listdir(exp_dir)
    target_file_formats = {
        r'^\d{2}_.*\.yml$': "config file",
        r'^\d{2}_.*\.yaml$': "config file",
        r'^\d{2}_.*\.sh$': "script file",
    }
    for filename in file_list:
        for format in target_file_formats.keys():
            if re.match(format, filename):
                logging.info("Found %s: %s",
                             target_file_formats[format],
                             filename)
                exe_files.append(filename)
    exe_files.sort()
    logging.info(exe_files)

    mkdir_cmds = [
        # output and quick check result directory
        ["mkdir", "-p", DIR_OUTPUT + "/" + DIR_QUICKCHECK],
        # directory to contain the data for downlink in real time
        ["mkdir", "-p", DIR_RESULT_REAL],
        # directory to contain the data for downlink as archived data
        ["mkdir", "-p", DIR_RESULT_ARCH],
        ]
    for cmd in mkdir_cmds:
        result = subprocess.run(cmd,
                                cwd=obs_dir,
                                capture_output=True,
                                text=True)
        if result.returncode != 0:
            logging.error("Error: %s", result.stderr)

    os.environ["OBS_DIR"] = obs_dir.split('/')[-1]

    # write stdout/err to syslog
    log_file = create_syslog(app_uid, obs_id)

    global_db = SqliteDict(DB_IFSW_GLOBAL_VARS)
    for user_num in range(NUM_APP_USER):
        add_user = global_db.update_list_element_if_equal(
            "app_uid",
            user_num,
            0x00,
            int(app_uid, 16))
        if add_user:
            global_db.update_list_element(
                "obs_id",
                user_num,
                int(obs_id, 16))
            break
    global_db.close()
    if not add_user:
        raise Exception("Full users.")

    exec_result = True
    app_name = []
    ContainerApp = ContainerAppManager()
    NativeApp = NativeAppManager()
    for exe_file in exe_files:
        global_db = SqliteDict(DB_IFSW_GLOBAL_VARS)
        global_db.update_list_element(
            "scp_num",
            user_num,
            int(exe_file[:2]))
        global_db.close()
        try:
            if exe_file.endswith(".yml") or exe_file.endswith(".yaml"):
                exec_result, app_name_yml = ContainerApp.execute_app(
                    exp_dir,
                    exe_file,
                    log_file)
                app_name.append(app_name_yml)
            elif exe_file.endswith(".sh"):
                exec_result, app_name_sh = NativeApp.execute_app(
                    exp_dir,
                    exe_file,
                    log_file)
                app_name.append(app_name_sh)
        except Exception:
            exec_result = False
        if not exec_result:
            logging.warning(f"Abnormal End: {exe_file}")
            break

    global_db = SqliteDict(DB_IFSW_GLOBAL_VARS)
    global_db.update_list_element("app_uid", user_num, 0x00)
    global_db.update_list_element("obs_id", user_num, 0x0000)
    global_db.update_list_element("scp_num", user_num, 0x00)
    global_db.close()

    # create tar.gz archive for quick check results (if exists)
    real_dirname = DIR_QUICKCHECK
    quick_check_results = obs_dir + "/" + DIR_OUTPUT + "/" + real_dirname
    quick_check_tarpath = (obs_dir
                           + "/"
                           + DIR_RESULT_REAL
                           + "/"
                           + real_dirname
                           + "_"
                           + DIRNAME_PREFIX_EXP
                           + app_uid[2:].zfill(2)
                           + "_"
                           + DIRNAME_PREFIX_OBS
                           + obs_id[2:].zfill(2)
                           + ".tar.gz")
    if os.listdir(quick_check_results):
        archive = tarfile.open(quick_check_tarpath, "w:gz")
        file_list = os.listdir(quick_check_results)
        for filename in file_list:
            archive.add(quick_check_results
                        + "/"
                        + filename, arcname=filename)
        archive.close()
        logging.info(
            "create tar.gz archive for quick check results: %s",
            quick_check_tarpath)
        arch_size = os.path.getsize(quick_check_tarpath)
        if arch_size > MAX_REAL_RESULT_SIZE:
            quick_check_tarpath = ""
            logging.info(
                "Too large quickCheck results. Size: %s \
                    exceeded permitted size: %s",
                arch_size, MAX_REAL_RESULT_SIZE)
    else:
        quick_check_tarpath = ""

    # create tar.gz archive for all results
    arch_filename = ("result_"
                     + DIRNAME_PREFIX_EXP
                     + app_uid[2:].zfill(2)
                     + "_"
                     + DIRNAME_PREFIX_OBS
                     + obs_id[2:].zfill(2)
                     + ".tar.gz")
    results_tarpath = (obs_dir
                       + "/"
                       + DIR_RESULT_ARCH
                       + "/"
                       + arch_filename)
    archive = tarfile.open(results_tarpath, "w:gz")
    file_list = os.listdir(obs_dir + "/" + DIR_OUTPUT)
    for filename in file_list:
        archive.add(obs_dir
                    + "/"
                    + DIR_OUTPUT
                    + "/"
                    + filename,
                    arcname=filename)
    archive.close()
    logging.info("create tar.gz archive for all results: %s",
                 results_tarpath)

    toGround_real = ""
    toGround_arch = ""
    if quick_check_tarpath != "" and os.path.exists(quick_check_tarpath):
        toGround_real = quick_check_tarpath.replace("/", "", 1)
    if os.path.exists(results_tarpath):
        toGround_arch = results_tarpath.replace("/", "", 1)

    response_code = E_OK
    if not exec_result:
        response_code = ER_UNDEF_ID

    parameter = [
        {"response_code": response_code},
        {"app_name": app_name},
        {"app_uid": app_uid},
        {"obs_id": obs_id},
        {"real_result": toGround_real},
        {"arch_result": toGround_arch},
    ]

    return parameter


def create_syslog(app_uid, obs_id):
    # write stdout/err to syslog
    today = datetime.datetime.now()
    today = today.strftime("%Y-%m-%d")
    syslog_dir = DIR_LOGS_APP + today
    if not os.path.isdir(syslog_dir):
        os.mkdir(syslog_dir)
    log_file = syslog_dir + "/" + DIRNAME_PREFIX_EXP + \
        app_uid[2:].zfill(2) + "_" + DIRNAME_PREFIX_OBS + \
        obs_id[2:].zfill(2) + ".log"
    return log_file
