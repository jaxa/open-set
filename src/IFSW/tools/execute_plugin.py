#!/usr/bin/python3
# coding: utf-8
# ----------------------------------------------------------------------
# Copyright 2025 Japan Aerospace Exploration Agency (JAXA)
# Licensed under the Apache License, Version 2.0 (see LICENSE for details).
# SPDX-License-Identifier: Apache-2.0
# ----------------------------------------------------------------------
"""
# About
[MISSION-OBC] command executer

"""
import sys
sys.path.append('/opt/open-set/src/IFSW')

import importlib
import logging
from config.load_config import (
    DIR_HANDLER_PLUGIN, ER_COMMAND_EXE, DB_IFSW_GLOBAL_VARS,
    E_OK, LOG_FORMAT, LOG_DATE_FORMAT
)
from tools.sqlite_dict import SqliteDict


def execute_plugin(command_code, plugin_name, *args, parameterCheck=False):
    path = DIR_HANDLER_PLUGIN
    path = path.replace("/", ".")

    command_name = "_".join(plugin_name.split("_")[2:])
    import_path = path + "." + plugin_name + "." + command_name
    module = importlib.import_module(import_path)

    Cmd = module.InvokeCommand(import_path)

    if parameterCheck:
        result = Cmd.check_parameter(*args)
        return result
    else:
        try:
            Cmd.pre_process(*args)
            Cmd.perform_process(*args)
            response_code = Cmd.post_process(command_code)
        except Exception as e:
            logging.error("Exception: \n%s", e)
            response_code = ER_COMMAND_EXE

        if response_code == E_OK:
            global_db = SqliteDict(DB_IFSW_GLOBAL_VARS)
            global_db.increment("command_counter")
            global_db["last_command_code"] = int(command_code)
            global_db.close()
        else:
            global_db = SqliteDict(DB_IFSW_GLOBAL_VARS)
            global_db.increment("command_reject_counter")
            global_db["last_reject_command_code"] = int(command_code)
            global_db["command_response_code"] = response_code
            global_db.close()
        return None


if __name__ == "__main__":
    logging.basicConfig(
        stream=sys.stdout,
        format=LOG_FORMAT,
        datefmt=LOG_DATE_FORMAT,
        level=logging.DEBUG,
    )
    command_code = sys.argv[1]
    plugin_name = sys.argv[2]
    args = sys.argv[3:]
    try:
        execute_plugin(command_code, plugin_name, *args, parameterCheck=False)
    except Exception as e:
        logging.error("Error while invoking command. Exception:\n%s", e)
