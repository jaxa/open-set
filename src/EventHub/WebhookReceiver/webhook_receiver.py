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
[MISSION-OBC] receives AlertManager webhook and publishes alerts via MQTT
"""
import sys
import logging
import json
from concurrent.futures import ThreadPoolExecutor
from http.server import BaseHTTPRequestHandler
from http.server import HTTPServer
from config.load_config import (
    DB_IFSW_GLOBAL_VARS, LOG_FORMAT, LOG_DATE_FORMAT, WEBHOOK_PORT, alertTBL
)
from tools.sqlite_dict import SqliteDict
from IR_handler import IR_handler


class AlertHandler(BaseHTTPRequestHandler):

    def build_alert_data(self, data):
        alert_data = {
            "status": data["status"],
            "alertname": data["alerts"][0]["labels"]["alertname"],
            "starts_at": data["alerts"][0]["startsAt"],
            "summary": data["alerts"][0]["annotations"]["summary"],
            "group_key": data["groupKey"]
        }
        return alert_data

    def do_POST(self):
        try:
            self.send_response(200)
            self.end_headers()
            data = json.loads(
                self.rfile.read(
                    int(self.headers['Content-Length'])
                )
            )
            alert_data = self.build_alert_data(data)
            if alert_data["alertname"] not in alertTBL.keys():
                pass
            else:
                logging.info(
                    "*** Recieved Data from AlertManager ***\n%s\n",
                    alert_data)
                executor = ThreadPoolExecutor()
                executor.submit(IR_handler, alert_data)
                executor.shutdown(wait=False)
        except Exception as e:
            logging.warning("Exception at web-hook receiver: \
                            %s\n******************************", e)


if __name__ == "__main__":
    global_db = SqliteDict(DB_IFSW_GLOBAL_VARS)
    global_db["fdir_event_flag"] = 0
    global_db.close()
    logging.basicConfig(
        stream=sys.stdout,
        format=LOG_FORMAT,
        datefmt=LOG_DATE_FORMAT,
        level=logging.DEBUG,
    )

    logging.info("Starts webhook receiver.")

    httpd = HTTPServer(('', WEBHOOK_PORT), AlertHandler)
    httpd.serve_forever()
