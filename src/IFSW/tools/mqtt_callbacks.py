#!/usr/bin/python3
# coding: utf-8
# ----------------------------------------------------------------------
# Copyright 2025 Japan Aerospace Exploration Agency (JAXA)
# Licensed under the Apache License, Version 2.0 (see LICENSE for details).
# SPDX-License-Identifier: Apache-2.0
# ----------------------------------------------------------------------
"""
# About
[MISSION-OBC] MQTT callback functions

# Note

"""
import logging


def on_connect(client, userdata, flag, rc):
    logging.info(">>>[MQTT] Connected with result code %s", str(rc))


def on_disconnect(client, userdata, rc):
    if rc != 0:
        logging.warning(">>>[MQTT] Unexpected disconnection.")
    else:
        logging.info(">>>[MQTT] Disconnected sucessfully.")


def on_publish(client, userdata, mid):
    logging.info(">>>[MQTT] publish finished: %s", str(mid))
