#!/bin/bash
# ----------------------------------------------------------------------
# Copyright 2025 Japan Aerospace Exploration Agency (JAXA)
# Licensed under the Apache License, Version 2.0 (see LICENSE for details).
# SPDX-License-Identifier: Apache-2.0
# ----------------------------------------------------------------------

IP_BUS_OBC="192.168.0.4"
COUNT=4
INTERVAL=0.2

while true; do
	read -r line
        PACKET_SIZE=64
        SIZE=`echo "$PACKET_SIZE $COUNT" | awk '{print $1*$2}'`
        #echo "$SIZE"

        RTT=$(ping -c ${COUNT} -i ${INTERVAL} ${IP_BUS_OBC} | grep "rtt min/avg/max/mdev" | cut -f 5 --delimiter=/)
        #echo "$RTT"

        BANDWIDTH=`echo "$SIZE $RTT 1000 8" | awk '{print $1*$3*$4/$2}'`
        echo "net_packets throughput=${BANDWIDTH}"
done
