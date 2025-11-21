#!/bin/bash
# ----------------------------------------------------------------------
# Copyright 2025 Japan Aerospace Exploration Agency (JAXA)
# Licensed under the Apache License, Version 2.0 (see LICENSE for details).
# SPDX-License-Identifier: Apache-2.0
# ----------------------------------------------------------------------
while true; do
    read -r line
    exited_count=$(docker ps -a --filter "status=exited" --format "{{.ID}}" | wc -l)
    echo "docker_n_containers_exited value=$exited_count"
done

