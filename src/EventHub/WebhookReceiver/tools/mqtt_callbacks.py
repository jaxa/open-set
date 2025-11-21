#!/usr/bin/python3
# coding: utf-8
#
# Copyright 2025 Japan Aerospace Exploration Agency (JAXA)
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.
#
# SPDX-License-Identifier: Apache-2.0

"""
# About
[IR] MQTT callback functions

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
