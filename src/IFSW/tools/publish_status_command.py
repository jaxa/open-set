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
import logging
import json
from config.load_config import TOPIC_STATUS_COMMAND


def publish_status_command(result, status_code, client):
    command_code = "{:#04x}".format(status_code)
    if result is not None:
        content = {"status_code": command_code, "parameter": result}
    else:
        content = {"status_code": command_code, "parameter": {}}

    topic = TOPIC_STATUS_COMMAND
    message = json.dumps(content)
    client.publish(topic, message)
    logging.info("[topic:%s, publish] Status command request issued: %s",
                 topic, message)
