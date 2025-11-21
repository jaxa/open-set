#!/usr/bin/python3
# coding: utf-8
# ----------------------------------------------------------------------
# Copyright 2025 Japan Aerospace Exploration Agency (JAXA)
# Licensed under the Apache License, Version 2.0 (see LICENSE for details).
# SPDX-License-Identifier: Apache-2.0
# ----------------------------------------------------------------------
"""
# About
[MISSION-OBC] control command server process
"""
import logging
import socket
import sys
from concurrent.futures import ThreadPoolExecutor
from config.load_config import (
    CONTROL_COMMAND_PORT, LOG_FORMAT, LOG_DATE_FORMAT,
    DB_IFSW_GLOBAL_VARS, BOOT_DEVICE_UNDEFINED,
    NUM_APP_USER
)
from control_command_invoker import command_invoker
from tools.sqlite_dict import SqliteDict


def command_server():
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, True)

    ip = ""
    port = CONTROL_COMMAND_PORT
    s.bind((ip, port))
    s.listen(5)

    while True:
        clientsocket, address = s.accept()
        logging.info(
            "**********************************************************")
        logging.info("Connection from %s has been established!\n", address)

        executor = ThreadPoolExecutor()
        executor.submit(command_invoker, clientsocket)
        executor.shutdown(wait=False)


if __name__ == "__main__":
    logging.basicConfig(
        stream=sys.stdout,
        format=LOG_FORMAT,
        datefmt=LOG_DATE_FORMAT,
        level=logging.DEBUG,
    )

    global_db = SqliteDict(DB_IFSW_GLOBAL_VARS)
    global_db["command_counter"] = 0
    global_db["last_command_code"] = 0xFF
    global_db["command_reject_counter"] = 0
    global_db["last_reject_command_code"] = 0xFF
    global_db["command_response_code"] = 0
    global_db["boot_device"] = BOOT_DEVICE_UNDEFINED
    global_db["nvme_number"] = 0
    global_db["app_uid"] = [0x00]*NUM_APP_USER
    global_db["obs_id"] = [0x0000]*NUM_APP_USER
    global_db["scp_num"] = [0x00]*NUM_APP_USER
    global_db["response_sequence_id"] = 0
    global_db.close()

    command_server()
