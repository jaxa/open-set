#!/usr/bin/python3
# coding: utf-8
# ----------------------------------------------------------------------
# Copyright 2025 Japan Aerospace Exploration Agency (JAXA)
# Licensed under the Apache License, Version 2.0 (see LICENSE for details).
# SPDX-License-Identifier: Apache-2.0
# ----------------------------------------------------------------------
""" 
# About 
- server tool for status command 

# Note
- must be waken up before start sending status command 
"""
# ---------------------------------------------------------------------------
# import libraries
# ---------------------------------------------------------------------------
import socket
import numpy as np
from concurrent.futures import ThreadPoolExecutor
from BUSOBC_consts import *
from status_command_handler import *

# ---------------------------------------------------------------------------
def status_command_server():
    # create socket
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    # enable SO_REUSEADDR option
    s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, True)
    # bind the socket to IP:Port
    ip = ""
    port = STATUS_COMMAND_PORT
    s.bind((ip, port))
    # start server
    s.listen(5)

    # init response sequence ID
    BUSOBC_consts.response_sequence_id = 0

    while True:
        # establish connection
        clientsocket, address = s.accept()
        print("**********************************************************")
        print(f"Connection from {address} has been established!\n")

        # starts status command handler in another thread.
        executor = ThreadPoolExecutor()
        executor.submit(status_command_handler, clientsocket)
        # shutdown the thread
        executor.shutdown(wait=False)


if __name__ == "__main__":
    status_command_server()
