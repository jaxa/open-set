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
Command file/response data creation tool for internal use

# Note
- EXjson (Extended JSON) is an extension of the normal JSON
  format text to a [header part + JSON part] structure.
"""
import numpy as np
import logging
import json
from config.load_config import (
    COMMAND_STRUCT, HEADER_SIZE
)


def get_params(fbytes):
    dty = np.dtype(COMMAND_STRUCT)
    chunk = np.frombuffer(fbytes, dtype=dty, count=1)
    header = chunk[0]
    command_sequenceID = header[5]
    command_code = header[7]
    json_txt_size = header[4]

    chunk = fbytes[HEADER_SIZE: HEADER_SIZE + json_txt_size].decode("utf-8")
    logging.info("Received control command:\n%s", fbytes)

    loads = json.loads(chunk)
    args = []

    if not loads["parameter"]:
        return loads, command_sequenceID, command_code, args
    for item in loads["parameter"]:
        key, val = item.popitem()
        args.append(val)
    logging.info("Args to be passed: %s", args)
    return loads, command_sequenceID, command_code, args
