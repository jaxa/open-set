#!/bin/bash
# ----------------------------------------------------------------------
# Copyright 2025 Japan Aerospace Exploration Agency (JAXA)
# Licensed under the Apache License, Version 2.0 (see LICENSE for details).
# SPDX-License-Identifier: Apache-2.0
# ----------------------------------------------------------------------

# Display Name for Telemetry
BOOT_DEVICE="boot_device"
SERIAL_NUMBER="serial_number"
POWER_ON_HOURS="power_on_hours"
POWER_CYCLE_COUNT="power_cycle_count"
TEMPERATURE="temperature"
ERROR_INFORMATION_LOG_ENTRIES="error_information_log_entries"
AVAILABLE_SPARE="available_spare"
CRITICAL_WARNING="critical_warning"
PERCENTAGE_USED="percentage_used"
UNSAFE_SHUTDOWNS="unsafe_shutdowns"
MEDIA_AND_DATA_INTEGRITY_ERRORS="media_and_data_integrity_errors"
RAW_READ_ERROR_RATE="raw_read_error_rate"
REALLOCATED_SECTOR_CT="reallocated_sector_ct"
HARDWARE_ECC_RECOVERED="hardware_ecc_recovered"
REALLOCATED_EVENT_COUNT="reallocated_event_count"
OFFLINE_UNCORRECTABLE="offline_uncorrectable"
UDMA_CRC_ERROR_COUNT="udma_crc_error_count"

# Define root elements for NVMe and SATA data parsing in JSON format.
ROOT_ELEMENT_NVME="nvme_smart_health_information_log" 
ROOT_ELEMENT_SD="ata_smart_attributes.table"

# Define smartctl exit status.
SMARTCTL_EXIT_STATUS=".smartctl.exit_status"

# Associative arrays mapping SMART attribute names to Telegraf measurement names.
declare -A SMART_CONFIGS_NVME=(
    ["power_on_hours"]="$POWER_ON_HOURS"
    ["power_cycles"]="$POWER_CYCLE_COUNT"
    ["temperature"]="$TEMPERATURE"
    ["critical_warning"]="$CRITICAL_WARNING"
    ["available_spare"]="$AVAILABLE_SPARE"
    ["percentage_used"]="$PERCENTAGE_USED"
    ["unsafe_shutdowns"]="$UNSAFE_SHUTDOWNS"
    ["media_errors"]="$MEDIA_AND_DATA_INTEGRITY_ERRORS"
    ["num_err_log_entries"]="$ERROR_INFORMATION_LOG_ENTRIES"
    ["serial_number"]="$SERIAL_NUMBER"
)

declare -A SMART_CONFIGS_SD=(
    ["Power_On_Hours"]="$POWER_ON_HOURS"
    ["Power_Cycle_Count"]="$POWER_CYCLE_COUNT"
    ["Temperature_Celsius"]="$TEMPERATURE"
    ["Raw_Read_Error_Rate"]="$RAW_READ_ERROR_RATE"
    ["Reallocated_Sector_Ct"]="$REALLOCATED_SECTOR_CT"
    ["Hardware_ECC_Recovered"]="$HARDWARE_ECC_RECOVERED"
    ["Reallocated_Event_Count"]="$REALLOCATED_EVENT_COUNT"
    ["Offline_Uncorrectable"]="$OFFLINE_UNCORRECTABLE"
    ["UDMA_CRC_Error_Count"]="$UDMA_CRC_ERROR_COUNT"
)

# Function to output Telegraf data.
output_telemetry(){
    device=$1
    telemetry=$2
    output=$3
    if [ "$output" != "null" ]; then
        if [ "$telemetry" == "$SERIAL_NUMBER" ]; then
            echo "smart,device=${device},${telemetry}=${output} ${telemetry}=0i"
        else
            echo "smart,device=${device} ${telemetry}=${output}i"
        fi
    fi
}

while true; do
    read -r line
    # Get disk usage information.
    DEVICE_ON_ROOT=$(findmnt / | tail -n -1 | awk '{print $2}')
    STATUS_POWERON_STORAGE=$(lsblk)

    # Loop through potential drive devices (nvme0, sda).
    for device in "nvme0" "sda"
    do
        # is power on?
        if [[ ! $STATUS_POWERON_STORAGE == *${device}* ]]; then
            # device is not power on
            continue
        fi
        # is boot device?
        if echo "$DEVICE_ON_ROOT" | grep -q "^/dev/${device}"; then
            echo "smart,device=${device} ${BOOT_DEVICE}=0i"
        fi
        # get values
        if [ ${device} = "nvme0" ]; then
            # create a jq query string for nvme
            query=""
            delim=""
            for key_name in "${!SMART_CONFIGS_NVME[@]}"; do
                if [ "$query" != "" ]; then
                    delim=","
                fi
                if [ $key_name != "serial_number" ]; then
                    query="${query}${delim}[\"${key_name}\",.${ROOT_ELEMENT_NVME}.${key_name}]"
                else
                    query="${query}${delim}[\"${key_name}\",.${key_name}]"
                fi
            done
            query="${query}"
            # execute smartctl command to get nvme information (csv format)
            STATUS_JSON=`sudo smartctl -a -j /dev/${device}`
            STATUS_EXIT=$(echo "$STATUS_JSON" | jq -r "${SMARTCTL_EXIT_STATUS}")
            if [ $STATUS_EXIT -ne 0 ]; then
                continue
            fi
            STATUS_LOG=$(echo "$STATUS_JSON" | jq -r "${query} | @csv" | sed -e "s/\"//g")
            for key_name in "${!SMART_CONFIGS_NVME[@]}"; do
                # get data by key_name from csv
                data=`echo "${STATUS_LOG}" | grep "${key_name}"` 
                if [ "$data" == "" ]; then
                    continue
                fi
                # get config (telemetry name)
                configs="${SMART_CONFIGS_NVME[${key_name}]}"
                # get value from csv data
                value=`echo "${data}" | sed -e "s/.*,//g" -e "s/ .*$//g"`
                # output telemetry
                output_telemetry "${device}" "${configs[0]}" "${value}"
            done
        else
            # create a jq query for sd
            query=".${ROOT_ELEMENT_SD}[] | [.name,.raw.string]"
            # execute smartctl command to get sd information (csv format)
            STATUS_JSON=`sudo smartctl -a -j /dev/${device}`
            STATUS_EXIT=$(echo "$STATUS_JSON" | jq -r "${SMARTCTL_EXIT_STATUS}")
            if [ $STATUS_EXIT -ne 0 ]; then
                continue
            fi
            STATUS_LOG=$(echo "$STATUS_JSON" | jq -r "${query} | @csv" | sed -e "s/\"//g")
           
            for key_name in "${!SMART_CONFIGS_SD[@]}"; do
                # get data by key_name from csv
                data=`echo "${STATUS_LOG}" | grep "${key_name}"` 
                if [ "$data" == "" ]; then
                    continue
                fi
                # get config (telemetry name)
                configs="${SMART_CONFIGS_SD[${key_name}]}"
                # get value from csv data
                value=`echo "${data}" | sed -e "s/.*,//g" -e "s/ .*$//g"`
                # output telemetry
                output_telemetry "${device}" "${configs[0]}" "${value}"
            done
        fi
    done
done