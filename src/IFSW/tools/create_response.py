#!/usr/bin/python3
# coding: utf-8
# ----------------------------------------------------------------------
# Copyright 2025 Japan Aerospace Exploration Agency (JAXA)
# Licensed under the Apache License, Version 2.0 (see LICENSE for details).
# SPDX-License-Identifier: Apache-2.0
# ----------------------------------------------------------------------
"""
# About
[MISSION-OBC] create status command file and responce messages

# Note

"""
import numpy as np
import logging
import struct
import json
from config.load_config import (
    E_OK, DB_IFSW_GLOBAL_VARS, BOBC_ASCII,
    HEADER_FORMAT
)
from tools.sqlite_dict import SqliteDict


def create_response(command_sequenceID, data, command_code, err=E_OK):
    UINT32_MAXSIZE = 0xFFFFFFFFFFF

    if err < np.iinfo(np.int8).min or err > np.iinfo(np.int8).max:
        logging.warning("Undefined response code: %s", err)

    classifier = np.array(BOBC_ASCII, dtype="u1")

    content = {"code": err, "message": data}
    json_txt = json.dumps(content)
    filesize = len(json_txt)

    if filesize > UINT32_MAXSIZE:
        logging.warning(
            f"File size is {filesize} byte while max size is \
                {UINT32_MAXSIZE} byte. Data over \
                    {UINT32_MAXSIZE} byte will be omitted.")
    length = np.uint32(filesize)
    global_db = SqliteDict(DB_IFSW_GLOBAL_VARS)
    sequenceID = global_db["response_sequence_id"]
    global_db.close()
    datatype = np.uint8(2)
    response_code = np.uint8(command_code)
    response_sequenceID = np.uint32(command_sequenceID)
    header = [
        *classifier,
        length,
        sequenceID,
        datatype,
        response_code,
        response_sequenceID,
    ]

    record_format = HEADER_FORMAT
    data = struct.pack(record_format, *header)

    exJSON = data + bytes(json_txt, "utf-8")

    return exJSON
