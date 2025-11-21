#!/bin/bash
# ----------------------------------------------------------------------
# Copyright 2025 Japan Aerospace Exploration Agency (JAXA)
# Licensed under the Apache License, Version 2.0 (see LICENSE for details).
# SPDX-License-Identifier: Apache-2.0
# ----------------------------------------------------------------------

while true; do
	read -r line
	CEFILE="/sys/devices/system/edac/mc/mc0/ce_count"
	UEFILE="/sys/devices/system/edac/mc/mc0/ue_count"
	if [ -f "$CEFILE" ]; then
		CECOUNT=$(sudo cat "$CEFILE")
		echo "ce count=${CECOUNT}"
	fi
	if [ -f "$UEFILE" ]; then
		UECOUNT=$(sudo cat "$UEFILE")
		echo "ue count=${UECOUNT}"
	fi
done
