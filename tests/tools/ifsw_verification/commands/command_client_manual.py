#!/usr/bin/python3
# coding: utf-8
# ----------------------------------------------------------------------
# Copyright 2025 Japan Aerospace Exploration Agency (JAXA)
# Licensed under the Apache License, Version 2.0 (see LICENSE for details).
# SPDX-License-Identifier: Apache-2.0
# ----------------------------------------------------------------------
""" 
# About 
- client tool for sending control command

# Note
- server have to be listening before starting commanding
"""
# ---------------------------------------------------------------------------
# import libraries
# ---------------------------------------------------------------------------
import numpy as np
import socket
from BUSOBC_consts import *  # constants
from mkJSON import create_request  # for command file creation

# ---------------------------------------------------------------------------

def command_client():
    UINT32_MAXSIZE = 0xFFFFFFFFFFF
    # create socket
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    # enable SO_REUSEADDR option
    s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, True)

    # connect to server
    ip = IP_MISSION_OBC
    port = CONTROL_COMMAND_PORT
    s.settimeout(COM_HANDLER_TIMEOUT) 
    s.connect((ip, port))

    command_sequenceID = 0
    while True:
        print("==========================================")
        print("please select a command ID from the list: ")
        print("  ID         |  NAME")
        for command in commandLIST:
            id, name = command.split("-")
            print("  " + id + "       |  " + name)

        command_id_str = input().strip()
        found = False
        for command in commandLIST:
            id, name = command.split("-")
            if id == command_id_str:
                found = True
                filename = command
        if not (found):
            print("Invalid command ID detected.")
            filename = "0xFE-Dummy"
        print("******************************************")
        print("[Send] Control Command : " + filename)


        # create command data
        try:
            exjson = create_request(command_sequenceID, filename)
        except Exception as e:
            print(f"[Warning: create_request] Failed to create EX json data.\n{e}")
            continue
        s.sendall(exjson)
        print("send data: \n", exjson)
        print("")


        dty = np.dtype(RESPONSE_STRUCT)
        # receive the result
        try:
            response = b""
            while True:
                recved = s.recv(MAX_RECEIVE_LENGTH)
                if response == b"":  # read first header
                    chunk = np.frombuffer(recved, dtype=dty, count=1)
                    header = chunk[0]
                    filesize_all = header[4] + HEADER_SIZE
                    # check data size
                    if header[4] > UINT32_MAXSIZE:
                        raise Exception(f"Over max data size. Max size is {UINT32_MAXSIZE} bytes while data size is {header[4]} bytes.")
                response += recved
                if len(response) == filesize_all:
                    break  # finish receiving
            print("received response: \n", response)
        except socket.timeout:
            print(
                "[Control Command Client: Recv] Timeout has detected. Command might not be executed."
            )
        command_sequenceID += 1  # count up


if __name__ == "__main__":
    command_client()
