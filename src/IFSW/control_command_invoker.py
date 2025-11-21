#!/usr/bin/python3
# coding: utf-8
# ----------------------------------------------------------------------
# Copyright 2025 Japan Aerospace Exploration Agency (JAXA)
# Licensed under the Apache License, Version 2.0 (see LICENSE for details).
# SPDX-License-Identifier: Apache-2.0
# ----------------------------------------------------------------------
"""
# About
[MISSION-OBC] control command invoker
- get/check paramaters
- publish command requests
"""
import logging
import os
import numpy as np
import socket
import subprocess
from concurrent.futures import ThreadPoolExecutor

from config.load_config import (
    DIR_HANDLER_PLUGIN, SEQ_COMMAND_LIST, RESPONSE_STRUCT,
    HEADER_SIZE, MOBC_ASCII, MAX_RECEIVE_LENGTH,
    DB_IFSW_GLOBAL_VARS, ER_UNDEF_ID, ER_COMMAND_EXE
)
from tools.create_response import create_response
from tools.get_params import get_params
from tools.execute_plugin import execute_plugin
from tools.sqlite_dict import SqliteDict


def command_invoker(clientsocket):
    logging.info("Command Invoker Started.")
    command_dirs = os.listdir(DIR_HANDLER_PLUGIN)

    seq_executor = {
        command_code: ThreadPoolExecutor(max_workers=1)
        for command_code in SEQ_COMMAND_LIST}
    executor = ThreadPoolExecutor()

    while True:
        try:
            logging.info(
                "**********************************************************"
                )
            dty = np.dtype(RESPONSE_STRUCT)
            file = clientsocket.recv(HEADER_SIZE)
            if file == b'':
                logging.info('Disconnected from command client.')
                logging.info('Command Invoker Stopped.')
                break
            chunk = np.frombuffer(file, dtype=dty, count=1)
            header = chunk[0]
            datasize = header[4]
            filesize_all = datasize + HEADER_SIZE
            file += clientsocket.recv(datasize)
            for i in range(len(MOBC_ASCII)):
                if header[i] != MOBC_ASCII[i]:
                    raise Exception(f"Target Identifier in header is \
                                    {header[0]}, \
                                    {header[1]}, \
                                    {header[2]} and \
                                    {header[3]}. \
                                    Not HOBC.\n\
                                    Received control command:\n{file}")
            if header[6] != 0x01:
                raise Exception(f"Invalid Data Type {header[6]}.\n\
                                Received control command:\n{file}")
            if len(file) < filesize_all:
                raise Exception(f"Received data size \
                                ({len(file)-HEADER_SIZE} bytes) \
                                is smaller than the size written in header \
                                ({datasize} bytes).\n\
                                Received control command:\n{file}")
            try:
                (json_txt, command_sequenceID,
                 command_code, args) = get_params(file)
            except Exception:
                extra_data = ""
                marker = ''.join(chr(value) for value in MOBC_ASCII)
                discarded_data = ''
                while True:
                    recv = clientsocket.recv(
                        MAX_RECEIVE_LENGTH, socket.MSG_PEEK)
                    if recv == b'':
                        break
                    extra_data += recv.decode('utf-8')
                    if marker in extra_data:
                        remove_index = extra_data.find(marker)
                        discarded_data = clientsocket.recv(remove_index)
                        break
                    discarded_data = clientsocket.recv(MAX_RECEIVE_LENGTH)
                    if len(discarded_data) < MAX_RECEIVE_LENGTH:
                        break
                raise Exception(f"Failed to get parameters \
                                from received data.\n\
                                The exact data size is not equal to \
                                the size written in header \
                                ({datasize} bytes).\n\
                                The extra data remaining in the \
                                receive buffer, \
                                {discarded_data}, is discarded.\n\
                                Received control command:\n{file}")

            target = [
                target
                for target in command_dirs
                if ("{:02x}".format(command_code) in target)
            ]
            if len(target) != 1:
                err_msg = (f'Undefined Command ID. Command not executed. \
                           Command ID: {"{:#04x}".format(command_code)}')
                logging.warning(err_msg)
                global_db = SqliteDict(DB_IFSW_GLOBAL_VARS)
                global_db.increment("command_reject_counter")
                global_db["last_reject_command_code"] = command_code
                global_db["command_response_code"] = ER_UNDEF_ID
                response = (f"SERVER > [ERROR] {err_msg}")
                exJSON = create_response(command_sequenceID,
                                         response,
                                         command_code,
                                         ER_UNDEF_ID)
                clientsocket.sendall(exJSON)
                global_db.increment("response_sequence_id")
                global_db.close()
                continue

            target = target[0]
            if not execute_plugin(command_code,
                                  target,
                                  *args,
                                  parameterCheck=True):
                err_msg = (f'Ill parameter detected. \
                           Command not executed. \
                           Command ID: {"{:#04x}".format(command_code)}')
                logging.warning(err_msg)
                global_db = SqliteDict(DB_IFSW_GLOBAL_VARS)
                global_db.increment("command_reject_counter")
                global_db["last_reject_command_code"] = command_code
                global_db["command_response_code"] = ER_COMMAND_EXE
                response = (f"SERVER > [ERROR] {err_msg}")
                exJSON = create_response(command_sequenceID,
                                         response,
                                         command_code,
                                         ER_COMMAND_EXE)
                clientsocket.sendall(exJSON)
                global_db.increment("response_sequence_id")
                global_db.close()
                continue

        except Exception as e:
            logging.warning("Error while analyzing command. \
                            Exception: \n%s", e)
            response = ("SERVER > [ERROR] Error while analyzing command. \
                        Command file may be ill-formatted, or, texts \
                        unrelated to commands were sent. \
                        No command information retreived \
                        (command_sequenceID in response is dummy).")
            exJSON = create_response(0, response, 0xFF, ER_COMMAND_EXE)
            clientsocket.sendall(exJSON)
            global_db = SqliteDict(DB_IFSW_GLOBAL_VARS)
            global_db.increment("response_sequence_id")
            global_db.close()
            continue

        logging.info("Command accepted. \
                     Command ID: %s", "{:#04x}".format(command_code))
        response = "SERVER > Command accepted. \
            Command ID: " + "{:#04x}".format(
            command_code
        )
        exJSON = create_response(command_sequenceID, response, command_code)
        clientsocket.sendall(exJSON)
        logging.info(
            "Successfully send the response to the client:\n%s", exJSON
        )
        global_db = SqliteDict(DB_IFSW_GLOBAL_VARS)
        global_db.increment("response_sequence_id")
        global_db.close()

        if command_code in SEQ_COMMAND_LIST:
            seq_executor[command_code].submit(invoke_command,
                                              command_code,
                                              target,
                                              *args)
        else:
            executor.submit(invoke_command, command_code, target, *args)


def invoke_command(command_code, target, *args):
    args = list(map(str, args))
    cmd = ["python3",
           "tools/execute_plugin.py",
           str(command_code), target,
           *args]
    subprocess.Popen(cmd, start_new_session=True)
