#!/usr/bin/python3
# coding: utf-8
# ----------------------------------------------------------------------
# Copyright 2025 Japan Aerospace Exploration Agency (JAXA)
# Licensed under the Apache License, Version 2.0 (see LICENSE for details).
# SPDX-License-Identifier: Apache-2.0
# ----------------------------------------------------------------------
"""
# About
[MISSION-OBC] create status command
"""
import numpy as np
import struct
import json
import logging
from config.load_config import (
    BOBC_ASCII, DB_IFSW_GLOBAL_VARS, HEADER_FORMAT
)
from tools.sqlite_dict import SqliteDict


def create_status_command(filename, parameter):
    UINT32_MAXSIZE = 0xFFFFFFFFFFF
    try:
        command_code = filename.split("_")[-1]
        if any(parameter):
            content = {"command_id": command_code, "parameter": parameter}
        else:
            content = {"command_id": command_code, "parameter": {}}
        json_content = json.dumps(content)

        filesize = len(json_content)
        if filesize > UINT32_MAXSIZE:
            logging.warning(
                f"File size is {filesize} byte while max size is \
                {UINT32_MAXSIZE} byte. \
                Data over {UINT32_MAXSIZE} byte will be omitted."
            )
            excess_size = filesize - UINT32_MAXSIZE
            content["parameter"] = str(parameter)[:-excess_size]
            json_content = json.dumps(content)
            filesize = len(json_content)

        # create extended json (header + json txt)
        classifier = np.array(BOBC_ASCII, dtype="u1")
        length = np.uint32(filesize)
        global_db = SqliteDict(DB_IFSW_GLOBAL_VARS)
        sequenceID = np.uint32(global_db["command_sequence_id"])
        global_db.close()
        datatype = np.uint8(1)
        command_id = np.uint8(int(command_code, 16))
        response_sequenceID = np.uint32(0)
        header = [
            *classifier,
            length,
            sequenceID,
            datatype,
            command_id,
            response_sequenceID,
        ]
        record_format = HEADER_FORMAT
        data = struct.pack(record_format, *header)
        data = data + bytes(json_content, "utf-8")
        return data
    except Exception as e:
        logging.warning("Failed to create internal command file.\n%s", e)
        return
