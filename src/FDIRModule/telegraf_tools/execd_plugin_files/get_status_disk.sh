#!/bin/bash
# ----------------------------------------------------------------------
# Copyright 2025 Japan Aerospace Exploration Agency (JAXA)
# Licensed under the Apache License, Version 2.0 (see LICENSE for details).
# SPDX-License-Identifier: Apache-2.0
# ----------------------------------------------------------------------

while true; do
    read -r line
    SYSTEM_DISK_USAGE=$(df / | tail -n 1 | awk '{print $5}' | sed 's/%//')
    DATA_DISK_USAGE=$(df /export/home | tail -n 1 | awk '{print $5}' | sed 's/%//')
    echo "data disk_usage=$DATA_DISK_USAGE"
    echo "system disk_usage=$SYSTEM_DISK_USAGE"
done