#!/usr/bin/python3
# coding: utf-8
# ----------------------------------------------------------------------
# Copyright 2025 Japan Aerospace Exploration Agency (JAXA)
# Licensed under the Apache License, Version 2.0 (see LICENSE for details).
# SPDX-License-Identifier: Apache-2.0
# ----------------------------------------------------------------------
"""
# About
[MISSION-OBC] directory monitoring service

# Note
- utilizes inotifywait and sqlite3

"""
import sqlite3
import os
import logging
import subprocess
import datetime
import sys
from config.load_config import (
    DIR_MONITORED, DB_FILE, DEBUG_MONITOR,
    LOG_FORMAT, LOG_DATE_FORMAT, LOCALHOST,
    MQTT_PORT, KEEP_ALIVE, TOPIC_DIR_MONITORING_STATUS
    )
import paho.mqtt.client as mqtt
from tools.mqtt_callbacks import on_disconnect, on_publish, on_connect


mon_dir = DIR_MONITORED


dbname = DB_FILE


debug = DEBUG_MONITOR


def updateDB(newline, dbcnt):
    conn = sqlite3.connect(dbname)
    cur = conn.cursor()

    splited = newline.split(" ")
    if len(splited) == 2:
        path, act = splited
        name = path.split("/")[-2]
        full = path
    else:
        path, act, name = splited
        full = path + name

    logging.debug("updateDB: TARGET = %s", full)

    isExist = os.path.exists(full)
    if isExist:
        if os.path.isfile(full):
            filesize = os.path.getsize(full)
        else:
            filesize = 0
        filestat = os.stat(full)

        attr = filestat.st_mode
        time = datetime.datetime.utcfromtimestamp(
            filestat.st_mtime
        ).isoformat()
    else:
        filesize = 0
        attr = 0
        time = datetime.datetime.utcnow().isoformat()

    # Confirm DB is already registered
    cur.execute("""SELECT EXISTS(SELECT * FROM file WHERE fullpath = ?)""",
                (full,))
    isRegistered = cur.fetchone()[0]

    if isRegistered:
        if "CREATE" in act:  # Timestamps for creation and update
            cur.execute(
                """UPDATE file SET directory = ?, filename = ?,
                attribute = ?, size = ?, isexist = ?, time_created = ?,
                time_updated = ? WHERE fullpath = ?
                """,
                (path, name, attr, filesize, isExist, time, time, full),
            )
        elif "DELETE" in act:  # Timestamps for delete and update
            cur.execute(
                """UPDATE file SET directory = ?, filename = ?,
                attribute = ?, size = ?, isexist = ?, time_updated = ?,
                time_deleted = ? WHERE fullpath = ?
                """,
                (path, name, attr, filesize, isExist, time, time, full),
            )
        else:  # Timestamp for update only
            cur.execute(
                """UPDATE file SET directory = ?, filename = ?,
                attribute = ?, size = ?, isexist = ?,
                time_updated = ? WHERE fullpath = ?
                """,
                (path, name, attr, filesize, isExist, time, full),
            )
    else:
        id = dbcnt
        dbcnt += 1
        if "CREATE" in act:
            cur.execute(
                """INSERT INTO file(
                ID, fullpath, directory, filename,
                attribute, size, isexist,
                time_created, time_updated)
                VALUES(?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (id, full, path, name, attr, filesize, isExist, time, time),
            )
        elif "DELETE" in act:
            cur.execute(
                """INSERT INTO file(
                ID, fullpath, directory, filename,
                attribute, size, isexist,
                time_updated, time_deleted)
                VALUES(?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (id, full, path, name, attr, filesize, isExist, time, time),
            )
        else:
            cur.execute(
                """INSERT INTO file(
                ID, fullpath, directory, filename,
                attribute, size, isexist, time_updated)
                VALUES(?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (id, full, path, name, attr, filesize, isExist, time),
            )

    conn.commit()

    if debug:
        logging.debug("====== TABLE ======")
        cur.execute("SELECT * FROM file ")
        rows = cur.fetchall()
        columns = [column[0] for column in cur.description]

        data = [row for row in rows]
        head = "|" + "|".join(columns) + "|"
        logging.debug("%s", head)
        logging.debug("|" + "-" * (len(head) - 2) + "|")
        for row in data:
            logging.debug("|" + " | ".join([str(col) for col in row]) + "|")
        logging.debug("===================")

    conn.close()
    return dbcnt


if __name__ == "__main__":

    logging.basicConfig(
        stream=sys.stdout,
        format=LOG_FORMAT,
        datefmt=LOG_DATE_FORMAT,
        level=logging.DEBUG,
    )

    client = mqtt.Client()
    client.on_connect = on_connect
    client.on_disconnect = on_disconnect
    client.on_publish = on_publish
    client.connect(LOCALHOST, MQTT_PORT, KEEP_ALIVE)
    client.loop_start()
    conn = sqlite3.connect(dbname)
    cur = conn.cursor()
    if debug:
        cur.execute("DROP TABLE IF EXISTS file")
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS file(
            ID INTEGER PRIMARY KEY, fullpath TEXT unique,
            directory TEXT, filename TEXT,
            attribute INTEGER, size INTEGER, isexist INTEGER,
            time_created TEXT, time_updated TEXT, time_deleted TEXT)
        """
    )

    conn.commit()

    cur.execute("SELECT * FROM file ")
    rows = cur.fetchall()
    dbcnt = len(rows)

    conn.close()

    # Use inotifywait to monitor the directory
    # Do not place file.db in the monitored directory
    # (DB update → change detected → DB update loop)
    # -e: detection events
    # -m: monitoring mode(exits after one event if not specified)
    # -r:recursively monitor directories
    cmd = [
        "inotifywait",
        "-e",
        "close_write",
        "-e",
        "moved_to",
        "-e",
        "moved_from",
        "-e",
        "move",
        "-e",
        "create",
        "-e",
        "delete",
        "-e",
        "delete_self",
        "-m",
        "-r",
        mon_dir,
    ]

    p = subprocess.Popen(
        cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True
    )
    cnt = 0
    while True:
        line = p.stdout.readline()
        if line:
            logging.debug("COUNT:%s", cnt)
            logging.debug("%s", line.strip())
            if cnt > 1:
                dbcnt = updateDB(line.strip(), dbcnt)

                topic = TOPIC_DIR_MONITORING_STATUS
                message = "monitor DB_count=" + str(dbcnt) + "i"
                client.publish(topic, message)
                logging.info("[topic:%s, publish] message: %s", topic, message)
            cnt += 1
        if not line and p.poll() is not None:
            logging.debug("END INOTIFYWAIT PROCESS")
            break
