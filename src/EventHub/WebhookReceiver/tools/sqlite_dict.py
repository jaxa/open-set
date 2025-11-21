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

import sqlite3
import pickle
import threading


class SqliteDict:
    def __init__(self, filename, tablename="dict"):
        self.conn = sqlite3.connect(filename, isolation_level=None)
        self.conn.execute("PRAGMA journal_mode=WAL;")
        self.tablename = tablename

        self.conn.execute(
            f"CREATE TABLE IF NOT EXISTS {tablename} \
                (key TEXT PRIMARY KEY, value BLOB)"
            )
        self.conn.commit()

        self.locks = {}

    def _get_lock(self, key):
        if key not in self.locks:
            self.locks[key] = threading.Lock()
        return self.locks[key]

    def __getitem__(self, key):
        cursor = self.conn.execute(
            f"SELECT value FROM {self.tablename} WHERE key=?", (key,)
            )
        row = cursor.fetchone()
        if row is None:
            raise KeyError(key)
        return pickle.loads(row[0])

    def __setitem__(self, key, value):
        with self._get_lock(key):
            self.conn.execute(
                f"INSERT OR REPLACE INTO {self.tablename} \
                    (key, value) VALUES (?, ?)",
                (key, pickle.dumps(value)),
            )
            self.conn.commit()

    def update_list_element(self, key, index, new_value):
        with self._get_lock(key):
            try:
                current_list = self[key]
            except KeyError:
                return False

            if index < 0 or index >= len(current_list):
                raise IndexError("Index out of range")

            current_list[index] = new_value
            self.conn.execute(
                f"INSERT OR REPLACE INTO {self.tablename} \
                    (key, value) VALUES (?, ?)",
                (key, pickle.dumps(current_list))
            )
            self.conn.commit()
            return True

    def update_list_element_if_equal(self, key, index,
                                     target_value, new_value):
        with self._get_lock(key):
            try:
                current_list = self[key]
            except KeyError:
                return False

            if index < 0 or index >= len(current_list):
                raise IndexError("Index out of range")

            if current_list[index] == target_value:
                current_list[index] = new_value
                self.conn.execute(
                    f"INSERT OR REPLACE INTO {self.tablename} \
                        (key, value) VALUES (?, ?)",
                    (key, pickle.dumps(current_list))
                )
                self.conn.commit()
                return True
            else:
                return False

    def increment(self, key):
        with self._get_lock(key):
            try:
                current_value = self[key]
            except KeyError:
                return False

            if not isinstance(current_value, (int, float)):
                raise ValueError(f"Value for key '{key}' is not a number")

            current_value += 1

            self.conn.execute(
                f"INSERT OR REPLACE INTO {self.tablename} \
                    (key, value) VALUES (?, ?)",
                (key, pickle.dumps(current_value))
            )
            self.conn.commit()
            return True

    def bitwise_or(self, key, value_to_or):
        with self._get_lock(key):
            try:
                current_value = self[key]
            except KeyError:
                return False

            result_value = current_value | value_to_or

            self.conn.execute(
                f"INSERT OR REPLACE INTO {self.tablename} \
                    (key, value) VALUES (?, ?)",
                (key, pickle.dumps(result_value))
            )
            self.conn.commit()
            return True

    def bitwise_and(self, key, value_to_and):
        with self._get_lock(key):
            try:
                current_value = self[key]
            except KeyError:
                return False

            result_value = current_value & value_to_and

            self.conn.execute(
                f"INSERT OR REPLACE INTO {self.tablename} \
                    (key, value) VALUES (?, ?)",
                (key, pickle.dumps(result_value))
            )
            self.conn.commit()
            return True

    def close(self):
        self.conn.close()
