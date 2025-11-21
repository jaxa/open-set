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
import os
import re
import subprocess
from config.load_config import E_OK, ER_IR_EXE, DB_IFSW_GLOBAL_VARS
from tools.sqlite_dict import SqliteDict


def ExecuteIR():
    response_code = E_OK
    try:
        global_db = SqliteDict(DB_IFSW_GLOBAL_VARS)
        app_uid = global_db["app_uid"]
        global_db.close()
        if max(app_uid) == 0x00:
            logging.info("No application is running. Ignore the alert.")
            return response_code

        array_of_jsons = check_if_app_exists()

        for container in array_of_jsons:
            config_file = container["ConfigFiles"]
            cmd = ["docker", "compose", "-f", config_file, "stop"]
            result = subprocess.run(cmd, capture_output=True, text=True)
            if result.returncode != 0:
                raise Exception("Error: %s", result.stderr)
            logging.info("Stopped container. Project = %s", config_file)

        user_dirs = os.listdir("/export/home")
        for user_dir in user_dirs:
            if re.match(r'^exp-[0-9a-fA-F]{2}$', user_dir):
                native_app_config_files = os.listdir(f"/export/home/\
                                                     {user_dir}")
                for native_app_config_file in native_app_config_files:
                    if not check_if_native_app(native_app_config_file):
                        continue
                    ps_list = get_native_app_ps_list(native_app_config_file)
                    for line in ps_list:
                        line = re.sub(r"\s+", ",", line)
                        pid = line.split(" ")[1]
                        cmd = ["kill", pid]
                        result = subprocess.Popen(
                            cmd,
                            stdout=subprocess.PIPE,
                            text=True)
                        logging.info(
                            "Stopped native app. Shell = {} ({})".format(
                                native_app_config_file, pid
                            )
                        )

    except Exception as e:
        logging.warning("Error: %s", e)
        response_code = ER_IR_EXE
    return response_code


def check_if_app_exists():
    cmd = ["docker", "compose", "ls", "--format", "json"]
    result = subprocess.Popen(cmd, stdout=subprocess.PIPE, text=True)
    array_of_jsons = eval(result.stdout.read())
    return array_of_jsons


def check_if_native_app(config_file):
    if not config_file.endswith('.sh'):
        return False
    try:
        nostr = config_file.split("_")[0]
        if len(nostr) != 2:
            return False
        no = int(nostr)
        if type(no) is int:
            return True
    except ValueError:
        return False
    return False


def get_native_app_ps_list(config_file):
    p1 = subprocess.Popen(["ps", "-ef"], stdout=subprocess.PIPE)
    p2 = subprocess.Popen(["grep", config_file], stdin=p1.stdout,
                          stdout=subprocess.PIPE)
    p3 = subprocess.Popen(["grep", "-v", "grep"], stdin=p2.stdout,
                          stdout=subprocess.PIPE)
    p1.stdout.close()
    p2.stdout.close()
    output, error = p3.communicate()
    if p3.returncode != 0:
        if error is None:
            pass
        else:
            logging.error("Error: %s", error)
    list = output.decode().split("\n")[:-1]
    return list
