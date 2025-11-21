#!/bin/bash
# ----------------------------------------------------------------------
# Copyright 2025 Japan Aerospace Exploration Agency (JAXA)
# Licensed under the Apache License, Version 2.0 (see LICENSE for details).
# SPDX-License-Identifier: Apache-2.0
# ----------------------------------------------------------------------

# variables
USERNAME="username"
FSCK_DEVICE_NAME="storage_device_name"


# Function to display the installation log
log() {
    local log_index=1
    
    if [[ "${FUNCNAME[1]}" == "check_error" ]]; then
        log_index=2
    fi
    
    local caller_func=${FUNCNAME[$log_index]:-${FUNCNAME[1]}}
    if [ -z "$caller_func" ]; then
        caller_func="Script"
    fi
    
    echo "[$(date +'%Y-%m-%d %H:%M:%S')] ${caller_func}: $1"
}

# Function to check a command result
check_error() {
    local exit_code=$?
    local step_name="$1"
    if [ $exit_code -ne 0 ]; then
        log "ERROR in ${step_name}. return code: ${exit_code}" >&2
        exit $exit_code
    fi
    log "${step_name} succeeded. "
}

# Install function to display the installation log
# Python
install_python() {
    log "Python installation started."

    sudo apt-get update -y
    sudo apt install -y python3 python3-dev python3-pip python3-venv
    check_error "Adding python3 software packages "

    python3 -m venv /opt/open-set/open-set_venv
    check_error "Creating a python virtual environment "

    source /opt/open-set/open-set_venv/bin/activate
    pip install -r /opt/open-set/src/Installer/pip_requirements.txt
    check_error "Installing python packages to the virtual environment "

    deactivate
    log "Installed Python version:"
    python3 --version
    log "Python successfully installed."
}

# Inotify(see https://github.com/inotify-tools/inotify-tools/blob/master/INSTALL for latest version)
install_inotify() {
    log "Inotify installation started."

    sudo apt install -y inotify-tools
    check_error "Installing a Inotify software packages "

    log "Installed Inotify version (messagess from inotify --help):"
    inotifywait --help

    log "Inotify successfully installed."
}

# Mosquitto(see https://mosquitto.org/download/ for latest version)
install_mosquitto() {
    log "Mosquitto installation started."

    sudo apt-add-repository -y ppa:mosquitto-dev/mosquitto-ppa
    check_error "Adding a mosquitto software package repository to apt "

    sudo apt install -y mosquitto mosquitto-clients
    check_error "Installing mosquitto software packages "

    log "Installed mosquitto version (messagess from inotify --help):"
    mosquitto --help

    log "Mosquitto successfully installed."
}

# Docker (see https://docs.docker.com/engine/install/ubuntu/ for latest version)
install_docker() {
    log "Docker installation started."

    sudo apt-get update -y
    sudo apt-get install -y ca-certificates curl gnupg lsb-release
    check_error "Adding software packages required by docker software "

    sudo install -m 0755 -d /etc/apt/keyrings
    sudo curl -fsSL https://download.docker.com/linux/ubuntu/gpg | sudo gpg --dearmor -o /etc/apt/keyrings/docker.gpg
    check_error "Adding a GPG key "
    sudo chmod a+r /etc/apt/keyrings/docker.gpg
    sudo echo "deb [arch="$(dpkg --print-architecture)" signed-by=/etc/apt/keyrings/docker.gpg] https://download.docker.com/linux/ubuntu "$(. /etc/os-release && echo "$VERSION_CODENAME")" stable" | sudo tee /etc/apt/sources.list.d/docker.list > /dev/null
    check_error "Adding a apt list for docker "

    sudo apt-get update -y
    sudo apt-get install -y docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin
    check_error "Installing docker and related software packages "

    sudo gpasswd -a $USERNAME docker
    check_error "Adding user $USERNAME to docker group "
    log "Installed docker version:"
    sudo docker --version
    sudo docker info
    log "Running hello-world container for a test:"

    sudo systemctl enable docker
    check_error "Enabling docker service "

    sudo systemctl start docker
    check_error "Starting docker service "

    sudo docker run --rm hello-world
    sudo docker rmi hello-world
    check_error "Verifying docker service "

    log "Docker successfully installed."
}

# Prometheus (see https://prometheus.io/download/ for latest version)
install_prometheus() {
    log "Prometheus installation started."

    wget https://github.com/prometheus/prometheus/releases/download/v2.47.0/prometheus-2.47.0.linux-amd64.tar.gz
    check_error "Downloading prometheus archive file "

    tar -xzvf prometheus-2.47.0.linux-amd64.tar.gz
    rm prometheus-2.47.0.linux-amd64.tar.gz
    sudo mv -v prometheus-2.47.0.linux-amd64 /
    check_error "Extracting prometheus archive file "

    log "Prometheus successfully installed. Still need to setup the prometheus.service"
}

# Alertmanager (see https://prometheus.io/download/ for latest version)
install_alertmanager() {
    log "Alertmanager installation started."

    wget https://github.com/prometheus/alertmanager/releases/download/v0.26.0/alertmanager-0.26.0.linux-amd64.tar.gz
    check_error "Downloading alertmanager archive file "

    tar -xzvf alertmanager-0.26.0.linux-amd64.tar.gz
    rm alertmanager-0.26.0.linux-amd64.tar.gz
    sudo mv -v alertmanager-0.26.0.linux-amd64 /
    check_error "Downloading alertmanager archive file "

    log "Alertmanager successfully installed. Still need to setup the alertmanager.service"
}

# ufw
install_ufw() {
    log "ufw installation started."

    sudo apt install -y ufw
    check_error "Installing a ufw software package "

    log "Installed ufw version:"
    ufw --version
    log "ufw successfully installed."
}

# shutdown_request
install_shutdown_request() {
    log "shutdown_request installation started."
    # sudo sed -i 's/# deb-src/deb-src/' /etc/apt/sources.list
    sudo sed -i 's/^Types: deb$/Types: deb deb-src/' /etc/apt/sources.list.d/ubuntu.sources
    sudo apt update
    sudo apt build-dep -y linux
    cd ../FDIRModule/shutdown_request_kernel_module/
    cp /boot/config-$(uname -r) ./
    make
    sudo make install
    sudo echo "shutdown_request" | sudo tee -a /etc/modules-load.d/shutdown_request.conf
    sudo systemctl restart systemd-modules-load.service
    log "Installed kernel module:"
    lsmod | grep shutdown_request
    log "shutdown_request successfully installed."
    cd ../../Installer/
}

# telegraf(see https://docs.influxdata.com/telegraf/v1/install/#download-and-install-telegraf for latest version)
install_telegraf() {
    log "telegraf installation started."

    curl -k --silent --location -O https://repos.influxdata.com/influxdata-archive.key
    check_error "Downloading publickey "


    FINGERPRINT="24C975CBA61A024EE1B631787C3D57159FC2F927"
    log "Verifying public key fingerprint ..."
    
    gpg --show-keys --with-fingerprint --with-colons ./influxdata-archive.key 2>&1 \
    | grep -q "^fpr:\+${FINGERPRINT}:\$"
    KEY_VALID=$?

    if [ $KEY_VALID -ne 0 ]; then
        log "ERROR: The fingerprint of the downloaded key does not match. Processing will be aborted." >&2
        rm -f influxdata-archive.key
        exit 1
    fi
    
    cat influxdata-archive.key \
    | gpg --dearmor \
    | sudo tee /etc/apt/trusted.gpg.d/influxdata-archive.gpg > /dev/null
    check_error "Adding a telegraf GPG key "

    echo 'deb [signed-by=/etc/apt/trusted.gpg.d/influxdata-archive.gpg] https://repos.influxdata.com/debian stable main' \
    | sudo tee /etc/apt/sources.list.d/influxdata.list
    check_error "Adding a apt list for telegraf "

    sudo apt-get update -y && sudo apt-get install -y telegraf smartmontools lm-sensors
    check_error "Installing telegraf and related packages "

    sudo gpasswd -a telegraf docker
    check_error "Adding user telegraf to docker group "

    log "Installed telegraf version:"
    telegraf --version

    echo 'Defaults:telegraf !requiretty, !syslog' | sudo EDITOR='tee -a' visudo
    echo 'telegraf ALL = NOPASSWD: /usr/bin/dmesg, /usr/sbin/smartctl, /usr/bin/cat' | sudo EDITOR='tee -a' visudo
    check_error "Adding sudo settings "

    sudo vi /opt/open-set/src/FDIRModule/telegraf_tools/telegraf.conf
    sudo vi /opt/open-set/src/FDIRModule/telegraf_tools/execd_plugin_files/get_status_smartctl.sh
    sudo vi /opt/open-set/src/FDIRModule/telegraf_tools/execd_plugin_files/get_status_throughput.sh

    rm -f influxdata-archive.key
    log "telegraf successfully installed. Still need to setup the telegraf.service"
}

# vsftpd
install_vsftpd() {
    log "vsftpd installation started."

    sudo apt install -y vsftpd
    check_error "Installing a vsftpd software package "

    sudo cp -v ../ServiceModule/ftp/vsftpd.conf /etc/vsftpd.conf
    check_error "Copying vsftpd software settings "

    sudo systemctl restart vsftpd.service
    check_error "Restarting the vsftpd service "

    log "vsftpd successfully installed."
}

# telemetry
install_telemetry() {
    log "telemetry installation started."

    sudo apt install -y cpufrequtils libcpufreq0 jq
    check_error "Installing packages for collecting telemetries "

    log "telemetry successfully installed."
}

# fsck
setup_fsck() {
    log "fsck setting started."

    # check if root partirion is set to run fsck every boot.
    sudo vi /etc/fstab
    sudo tune2fs -c 1 /dev/${FSCK_DEVICE_NAME}
    check_error "Configuring the device containing the root partition to run fsck on every boot "

    log "/etc/fstab setting is as follows:"
    cat /etc/fstab
    log "finish fsck setup successfully."
}

# logger
setup_logger() {
    log "log setting started."
    # sudo bash setup_logger.sh

    # directory where logs for journald saved
    sudo mkdir -pv /var/log/journal
    sudo systemd-tmpfiles --create --prefix /var/log/journal
    sudo systemctl restart systemd-journald
    check_error "Setting a journal service "

    # customize log file name as /var/log/[service name]_YYYY-MM-DD.log
    sudo cp -v ../ServiceModule/config/log/rsyslog.conf /etc/rsyslog.conf
    check_error "Setting log files "

    # log rotation settings
    sudo rm -rf /etc/logrotate.d/*
    sudo cp -v ../ServiceModule/config/log/logrotate.d/rsyslog /etc/logrotate.d/rsyslog
    sudo systemctl restart rsyslog.service
    check_error "Setting a rsyslog service "

    log "finish log setup successfully."
}

# IFSW
setup_ifsw() {
    log "IFSW setting started."

    sudo mkdir -pv /export/home/exp-01/obs-0001
    sudo chown -R ${USERNAME}:${USERNAME} /export/home
    check_error "Creating user directories "

    sudo vi /opt/open-set/src/IFSW/config/config.ini
    sudo vi /opt/open-set/src/EventHub/WebhookReceiver/config/config.ini
    sudo vi /opt/open-set/tests/tools/ifsw_verification/commands/BUSOBC_consts.py
    log "finish IFSW setup successfully."
}

# timesyncd
setup_timesyncd() {
    log "timesyncd setting started."
    sudo apt install -y systemd-timesyncd
    check_error "Installing a timesyncd software package "
    # edit timeserver address(only if required)
    sudo vi /etc/systemd/timesyncd.conf
    log "finish timesyncd setup successfully."
}

# make directories & copy config files
setup_services() {
    # make system directories
    sudo mkdir -pv /mnt/open-set
    sudo chown -R ${USERNAME}:${USERNAME} /mnt/open-set
    mkdir -pv /mnt/open-set/trash
    mkdir -pv /mnt/open-set/files
    # mkdir -pv /mnt/open-set/docker-root
    # mkdir -pv /mnt/open-set/initialdata

    # make symbolic links
    sudo ln -s /var /home/${USERNAME}/var
    sudo ln -s /export /home/${USERNAME}/export
    sudo ln -s /mnt /home/${USERNAME}/mnt

    # copy system shell scripts
    sudo mkdir -pv /opt/open-set/sys/
    sudo cp -v /opt/open-set/src/ServiceModule/shell/* /opt/open-set/sys/
    sudo cp -v /opt/open-set/src/FDIRModule/telegraf_tools/execd_plugin_files/* /opt/open-set/sys/
    sudo chmod +x /opt/open-set/sys/*

    # copy service config files
    sudo cp -v /opt/open-set/src/EventHub/mosquitto_conf/mosquitto.conf /etc/mosquitto/mosquitto.conf

    sudo mkdir -pv /prometheus-2.47.0.linux-amd64/rule_files/
    sudo cp -v /opt/open-set/src/FDIRModule/prometheus_tools/prometheus.yml /prometheus-2.47.0.linux-amd64/
    sudo cp -v /opt/open-set/src/FDIRModule/prometheus_tools/rule_files/* /prometheus-2.47.0.linux-amd64/rule_files/

    sudo cp -v /opt/open-set/src/FDIRModule/alertmanager_tools/alertmanager.yml /alertmanager-0.26.0.linux-amd64/

    sudo cp -v /opt/open-set/src/FDIRModule/telegraf_tools/telegraf.conf /etc/telegraf/telegraf.conf

    sudo cp -v /opt/open-set/src/ServiceModule/config/log/rsyslog.conf /etc/rsyslog.conf

    # place service unit files to appropriate directories
    sudo cp -v /opt/open-set/src/ServiceModule/config/serviceFile/to_etc/* /etc/systemd/system/
    sudo cp -v /opt/open-set/src/ServiceModule/config/serviceFile/to_lib/* /lib/systemd/system/
    sudo cp -v ../ServiceModule/config/timerFile/health_check.timer /etc/systemd/system/

    sudo systemctl daemon-reload
    sudo systemctl restart rsyslog

    # set system error counter
    sudo touch /var/log/error
}

# setup & restart all services
start_services() {
    log "Now restart all Open-SET services."

    for service in systemd-timesyncd ifsw-server ifsw-client ifsw-monitoring alertmanager health_check.timer health_check prometheus webhook_receiver telegraf docker logrotate mosquitto
    do
        sudo systemctl enable ${service}
        sudo systemctl start ${service}
        sudo systemctl restart ${service}
    done
    # Note. 
    # Excluding check-partitions.service because it is a service executed once by fsck.

    log "Successfully finished installation."
}

# check services status
check_services() {
    log "Check Open-SET services status:"
    for service in systemd-timesyncd ifsw-server ifsw-client ifsw-monitoring alertmanager health_check.timer prometheus webhook_receiver telegraf docker mosquitto
    do
        sudo systemctl status ${service} --no-pager
        check_error "Checking service ${service} status "
    done
}


check_test() {
    log "Check test"
    date
    check_error "date command"
}
# Select the software to install
read -p "Please select the software to install (0: All of 1-18, 1: Python, 2: Inotify, 3: Mosquitto, 4: Docker, 5: Prometheus, 6: Alertmanager, 7: ufw, 8: shutdown_request, 9: telegraf, 10: vsftpd, 11: telemetry, 12: fsck setup, 13: logger setup, 14: IFSW setup, 15: timesyncd setup, 16: Setup all services, 17: Restart all services, 18: Check services status): " choice

# Execute functions according to the selected software
case $choice in
0)
    install_python
    install_inotify
    install_mosquitto
    install_docker
    install_prometheus
    install_alertmanager
    install_ufw
    install_shutdown_request
    install_telegraf
    install_vsftpd
    install_telemetry
    setup_fsck
    setup_logger
    setup_ifsw
    setup_timesyncd
    setup_services
    start_services
    check_services
    ;;
1)
    install_python
    ;;
2)
    install_inotify
    ;;
3)
    install_mosquitto
    ;;
4)
    install_docker
    ;;
5)
    install_prometheus
    ;;
6)
    install_alertmanager
    ;;
7)
    install_ufw
    ;;
8)
    install_shutdown_request
    ;;
9)
    install_telegraf
    ;;
10)
    install_vsftpd
    ;;
11)
    install_telemetry
    ;;
12)
    setup_fsck
    ;;
13)
    setup_logger
    ;;
14)
    setup_ifsw
    ;;
15)
    setup_timesyncd
    ;;
16)
    setup_services
    ;;
17)
    start_services
    ;;
18)
    check_services
    ;;
19)
    check_test
    ;;
*)
    echo "[ERR] Invalid number specified. choose from 0-18."
    ;;
esac
