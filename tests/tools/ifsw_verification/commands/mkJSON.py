#!/usr/bin/python3
# coding: utf-8
# ----------------------------------------------------------------------
# Copyright 2025 Japan Aerospace Exploration Agency (JAXA)
# Licensed under the Apache License, Version 2.0 (see LICENSE for details).
# SPDX-License-Identifier: Apache-2.0
# ----------------------------------------------------------------------
""" 
# About 
- command/response creation tools

# Note
- EXJSON = original header + JSON-texts
"""
# ---------------------------------------------------------------------------
# import libraries
# ---------------------------------------------------------------------------
import numpy as np
import struct
import os
import json
import BUSOBC_consts
from BUSOBC_consts import *

# ---------------------------------------------------------------------------
# request creation tool
# ---------------------------------------------------------------------------
def create_request(command_sequenceID, filename):
    # header setting
    classifier = np.array(MOBC_ASCII, dtype="u1")  # Target Identifier
    in_txt = DIR_JSON + "/" + filename + ".json"
    filesize = os.path.getsize(in_txt)
    length = np.uint32(filesize)  # total length of command file
    sequenceID = np.uint32(command_sequenceID) # sequence ID of command transmission
    datatype = np.uint8(1)  # command
    command_id = np.uint8(int(filename.split("-")[0], 16)) # get command ID
    response_sequenceID = np.uint32(0) # sequence ID of response (0 when commanding)
    header = [
        *classifier,
        length,
        sequenceID,
        datatype,
        command_id,
        response_sequenceID,
    ]

    # json-text
    in_txt = "JSON/" + filename + ".json"
    fin = open(in_txt, "r")
    json_txt = fin.read()

    # header
    record_format = HEADER_FORMAT
    data = struct.pack(record_format, *header)

    # add json-text
    exjson = data + bytes(json_txt, "utf-8")

    return exjson

# ---------------------------------------------------------------------------
# response creation tool
# ---------------------------------------------------------------------------
def create_response(command_sequenceID, data, command_code, err=E_OK):

    if err < np.iinfo(np.int8).min or err > np.iinfo(np.int8).max:
        print("[Internal Warning] Undefined response code: ", err)

    classifier = np.array(MOBC_ASCII, dtype="u1")  # target
    # json txt
    content = {"code": err, "message": data}
    json_txt = json.dumps(content)
    filesize = len(json_txt)

    length = np.uint32(filesize)
    sequenceID = np.uint32(BUSOBC_consts.response_sequence_id) # sequence ID for responses
    datatype = np.uint8(2)  # response
    response_code = np.uint8(command_code)  # command ID
    response_sequenceID = np.uint32(command_sequenceID)  # corresponding command sequense ID
    header = [
        *classifier,
        length,
        sequenceID,
        datatype,
        response_code,
        response_sequenceID,
    ]

    # header
    record_format = HEADER_FORMAT
    data = struct.pack(record_format, *header)

    # add json-text
    exjson = data + bytes(json_txt, "utf-8")

    return exjson
