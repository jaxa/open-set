#!/bin/bash
# ----------------------------------------------------------------------
# Copyright 2025 Japan Aerospace Exploration Agency (JAXA)
# Licensed under the Apache License, Version 2.0 (see LICENSE for details).
# SPDX-License-Identifier: Apache-2.0
# ----------------------------------------------------------------------

function status_dmesg() {
    LINENUM=`sudo dmesg | wc -l`
    ERRORNUM=`sudo dmesg -l emerg,alert,crit,err | wc -l`
    echo "dmesg length=${LINENUM}i"
    echo "dmesg error=${ERRORNUM}i"
}

function status_syslog() {
    LOGFILE="/var/log/error"
    if [ -f "$LOGFILE" ]; then
        ERRORNUM=$(sudo cat "$LOGFILE" | wc -l)
        echo "syslog error=${ERRORNUM}i"
    fi
}

function status_services() {
    SERVICE_UNITS=(
        "systemd-timesyncd.service"
        "ssh.service"
        "vsftpd.service"
        "logrotate.timer"
        "health_check.timer"
        "docker.service"
        "mosquitto.service"
        "telegraf.service"
        "prometheus.service"
        "webhook_receiver.service"
        "alertmanager.service"
        "ifsw-monitoring.service"
        "ifsw-client.service"
        "ifsw-server.service"
        "network.target"
    )

    count_failed_services=0
    # check
    check_service_status() {
        local service_unit="$1"
        systemctl status "$service_unit" | grep "Active: active" > /dev/null
        if [ $? -eq 0 ]; then
            return 0 # OK
        else
            return 1 # NG
        fi
    }

    # result
    service_bit=1
    service_status=0
    for service_unit in "${SERVICE_UNITS[@]}"; do
        check_service_status "$service_unit"
        if [ $? -eq 0 ]; then
            service_status=$((service_status | service_bit))
        else
            count_failed_services=$((count_failed_services + 1))
        fi
        service_bit=$((service_bit << 1))
    done

    echo "service stat=${service_status}i"
    echo "status failed_num=${count_failed_services}i"
}

if [ "$1" == "dmesg" ]; then
    status_dmesg
elif [ "$1" == "syslog" ]; then
    status_syslog
elif [ "$1" == "services" ]; then
    status_services
fi