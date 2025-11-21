#!/usr/bin/python3
# coding: utf-8
# ----------------------------------------------------------------------
# Copyright 2025 Japan Aerospace Exploration Agency (JAXA)
# Licensed under the Apache License, Version 2.0 (see LICENSE for details).
# SPDX-License-Identifier: Apache-2.0
# ----------------------------------------------------------------------
"""
# About
[MISSION-OBC] status command client process

# Note
- utilizes pub/sub message broker
    - subscribes status command topic
    - when receive a message, send a status command to the BUS-OBC server.
    - messages for status command topic shall
    include the status command's name and parameters.
        - control command manager is responsible for publishing the message.
"""
import socket
import json
import logging
import sys
import numpy as np
import time
import paho.mqtt.client as mqtt
from config.load_config import (
    TOPIC_STATUS_COMMAND, DB_IFSW_GLOBAL_VARS, IP_BUS_OBC,
    STATUS_COMMAND_PORT, RETRY_INTERVAL, RESPONSE_STRUCT,
    HEADER_SIZE, LOCALHOST, MQTT_PORT, KEEP_ALIVE,
    LOG_FORMAT, LOG_DATE_FORMAT, COM_HANDLER_TIMEOUT
)
from tools.sqlite_dict import SqliteDict
from tools.create_status_command import create_status_command
from tools.mqtt_callbacks import on_disconnect


def on_connect(client, userdata, flag, rc):
    logging.info(">>>[MQTT] Connected with result code %s", str(rc))
    # start status commanding subscription
    topic = TOPIC_STATUS_COMMAND
    client.subscribe(topic)


def on_message(client, userdata, msg):
    # use connected socket
    global status_command_socket

    logging.info("**********************************************************")
    logging.info(
        "[topic:%s, subscribe] Received message: '%s', with QoS %s",
        msg.topic,
        str(msg.payload),
        str(msg.qos),
    )

    try:
        loads = json.loads(msg.payload)
        command_code = loads["status_code"]
        parameter = loads["parameter"]

        filename = "status_command_" + command_code
        status_command = create_status_command(filename, parameter)

        logging.info(
            "Start sending status command request to the server. \
                command code : " + command_code
        )
    except Exception as e:
        logging.warning("Exception: \n%s", e)

    while True:
        try:
            status_command_socket.sendall(status_command)
            logging.info(
                "Successfully send the status command \
                    request to the server :\n%s", status_command
            )
            logging.info("Command code : " + command_code)
            global_db = SqliteDict(DB_IFSW_GLOBAL_VARS)
            global_db.increment("status_command_counter")
            global_db["status_last_command_code"] = int(command_code, 16)
            global_db.close()
            break
        except socket.error:
            logging.warning("Lost connection. \
                            Trying reconnection and sending the command...")
            while True:
                try:
                    status_command_socket.connect((IP_BUS_OBC,
                                                   STATUS_COMMAND_PORT))
                    break
                except Exception as e:
                    logging.warning("Exception: \n%s", e)
                    time.sleep(RETRY_INTERVAL)
            logging.info("Successfully reconnected to %s:%s.\n",
                         IP_BUS_OBC,
                         STATUS_COMMAND_PORT)
        except Exception as e:
            logging.warning("Exception: \n%s", e)
            logging.info("Command code : " + command_code)
            global_db = SqliteDict(DB_IFSW_GLOBAL_VARS)
            global_db.increment("status_command_reject_counter")
            global_db["status_last_reject_command_code"] = int(
                command_code, 16)
            global_db.close()
            break

    global_db = SqliteDict(DB_IFSW_GLOBAL_VARS)
    global_db.increment("command_sequence_id")
    global_db.close()
    dty = np.dtype(RESPONSE_STRUCT)

    try:
        response = status_command_socket.recv(HEADER_SIZE)
        chunk = np.frombuffer(response, dtype=dty, count=1)
        header = chunk[0]
        datasize = header[4]
        filesize_all = header[4] + HEADER_SIZE
        response += status_command_socket.recv(datasize)
        if len(response) < filesize_all:
            logging.info(f"Received data size \
                         ({len(response)-HEADER_SIZE} bytes) is \
                            smaller than the size written in header \
                                ({datasize} bytes).")

        logging.info("received response: \n%s", response)

    except socket.error:
        logging.warning("Lost connection. \
                        Command might not be executed. \
                        Trying reconnection...")
        while True:
            try:
                status_command_socket.connect((IP_BUS_OBC,
                                               STATUS_COMMAND_PORT))
                break
            except Exception as e:
                logging.warning("Exception: \n%s", e)
                time.sleep(RETRY_INTERVAL)
        logging.info("Successfully reconnected to %s:%s.\n",
                     IP_BUS_OBC,
                     STATUS_COMMAND_PORT)

    except socket.timeout:
        logging.warning("Recv Timeout has detected. \
                        Command might not be executed.")
    except Exception as e:
        logging.warning("Exception: \n%s", e)

    global_db = SqliteDict(DB_IFSW_GLOBAL_VARS)
    global_db.increment("command_sequence_id")
    logging.info("updated: status_command_counter = %s",
                 global_db["status_command_counter"])
    logging.info("updated: status_command_reject_counter = %s",
                 global_db["status_command_reject_counter"])
    logging.info("updated: status_last_command_code = %s",
                 global_db["status_last_command_code"])
    logging.info("updated: status_last_reject_command_code = %s",
                 global_db["status_last_reject_command_code"])
    global_db.close()


def status_command_client():

    client = mqtt.Client()
    client.on_connect = on_connect
    client.on_disconnect = on_disconnect
    client.on_message = on_message

    client.connect(LOCALHOST, MQTT_PORT, KEEP_ALIVE)

    client.loop_forever()


if __name__ == "__main__":
    logging.basicConfig(
        stream=sys.stdout,
        format=LOG_FORMAT,
        datefmt=LOG_DATE_FORMAT,
        level=logging.DEBUG,
    )

    status_command_socket = socket.socket(socket.AF_INET,
                                          socket.SOCK_STREAM)
    status_command_socket.setsockopt(socket.SOL_SOCKET,
                                     socket.SO_REUSEADDR, True)
    status_command_socket.settimeout(COM_HANDLER_TIMEOUT)
    global_db = SqliteDict(DB_IFSW_GLOBAL_VARS)
    global_db["status_command_counter"] = 0
    global_db["status_command_reject_counter"] = 0
    global_db["status_last_command_code"] = 0xFF
    global_db["status_last_reject_command_code"] = 0xFF
    global_db["command_sequence_id"] = 0
    global_db.close()

    while True:
        try:
            status_command_socket.connect((IP_BUS_OBC,
                                           STATUS_COMMAND_PORT))
            break
        except socket.error:
            logging.warning("Failed to connect. try reconnect...")
            time.sleep(RETRY_INTERVAL)

    logging.info(
        "**********************************************************"
        )
    logging.info("Connection between %s:%s has been established!\n",
                 IP_BUS_OBC,
                 STATUS_COMMAND_PORT)
    status_command_client()
