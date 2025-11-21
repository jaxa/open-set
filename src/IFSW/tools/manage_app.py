#!/usr/bin/python3
# coding: utf-8
# ----------------------------------------------------------------------
# Copyright 2025 Japan Aerospace Exploration Agency (JAXA)
# Licensed under the Apache License, Version 2.0 (see LICENSE for details).
# SPDX-License-Identifier: Apache-2.0
# ----------------------------------------------------------------------
"""
# About
[MISSION-OBC] manage native app

"""
import logging
import os
import subprocess
import hashlib
import re
import time
import json
from datetime import datetime, timezone
from config.load_config import (
    DIR_HOME, DIRNAME_PREFIX_EXP, CODE_ANOTHER_SERVICE,
    DIRNAME_PREFIX_OBS, DIR_QUICKCHECK, DIR_RESULT_REAL,
    DIR_RESULT_ARCH, CONTAINER_NAME_NOT_SET
)


class AppManager:
    def __init__(self):
        self.exp_dir = ""
        self.obs_dir = ""
        self.toGround_real = ""
        self.toGround_arch = ""

    def get_app_info(self):
        pass

    def deploy_app(self, deploy_method, image_file, app_uid):
        self.exp_dir = DIR_HOME + DIRNAME_PREFIX_EXP + app_uid[2:].zfill(2)

        method_code = int(deploy_method, 16)
        if method_code == CODE_ANOTHER_SERVICE:
            cmd = ["systemctl", "restart", "scfw-node"]
            result = subprocess.run(cmd, capture_output=True, text=True)
            if result.returncode != 0:
                logging.error("Error: %s", result.stderr)

    def execute_app(self):
        pass

    def get_result(self, app_uid, obs_id):
        self.exp_dir = DIR_HOME + DIRNAME_PREFIX_EXP + app_uid[2:].zfill(2)
        self.obs_dir = (self.exp_dir
                        + "/"
                        + DIRNAME_PREFIX_OBS
                        + obs_id[2:].zfill(2))
        real_dirname = DIR_QUICKCHECK
        self.toGround_real = (self.obs_dir
                              + "/"
                              + DIR_RESULT_REAL
                              + "/"
                              + real_dirname
                              + "_"
                              + DIRNAME_PREFIX_EXP
                              + app_uid[2:].zfill(2)
                              + "_"
                              + DIRNAME_PREFIX_OBS
                              + obs_id[2:].zfill(2)
                              + ".tar.gz")
        arch_filename = ("result_"
                         + DIRNAME_PREFIX_EXP
                         + app_uid[2:].zfill(2)
                         + "_"
                         + DIRNAME_PREFIX_OBS
                         + obs_id[2:].zfill(2)
                         + ".tar.gz")
        self.toGround_arch = (self.obs_dir
                              + "/"
                              + DIR_RESULT_ARCH
                              + "/"
                              + arch_filename)

        if not os.path.exists(self.toGround_real):
            self.toGround_real = ""


class ContainerAppManager(AppManager):
    def get_app_info(self):
        super().get_app_info()
        cmd = ["docker",
               "images",
               "--format",
               "'{{.Repository}},{{.Tag}},{{.ID}},{{.CreatedAt}},{{.Size}}'"]
        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode != 0:
            logging.error("Error: %s", result.stderr)
        docker_image_all = result.stdout.strip()

        lines = docker_image_all.split('\n')
        utc_lines = []

        for line in lines:
            parts = line.split(',')
            if len(parts) == 5:
                created_at_str = parts[3]
                created_at_utc = datetime.strptime(
                    created_at_str,
                    "%Y-%m-%d %H:%M:%S %z %Z").astimezone(timezone.utc)
                parts[3] = created_at_utc.isoformat()
                utc_lines.append(','.join(parts))

        docker_image_all = '\n'.join(utc_lines)

        return docker_image_all

    def deploy_app(self, deploy_method, image_file, app_uid):
        super().deploy_app(deploy_method, image_file, app_uid)

        target = self.exp_dir + "/" + image_file
        logging.info("Image file %s deploying... ", target)

        cmd = ["docker", "load", "-i", target]
        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode != 0:
            logging.error("Error: %s", result.stderr)
        logging.info(result.stdout)
        # --format "{{.Repository}}:{{.Tag}}" (--> ex. hello-world:latest)
        image_tag = result.stdout.split(" ")[2][:-1]

        cmd = ["docker", "inspect", "-f", "'{{.Created}}'", image_tag]
        p1 = subprocess.run(cmd, capture_output=True, text=True)
        if p1.returncode != 0:
            logging.error("Error: %s", p1.stderr)
        creation_time_str = p1.stdout.replace("'", "")

        cmd = ["date",
               "-d",
               creation_time_str,
               "-u",
               "+%Y-%m-%dT%H:%M:%S.%N%z"]
        p2 = subprocess.run(cmd, capture_output=True, text=True)
        if p2.returncode != 0:
            logging.error("Error: %s", p2.stderr)
        creation_time = p2.stdout.strip()

        return image_tag, creation_time

    def execute_app(self, exp_dir, exe_file, log_file):
        super().execute_app()
        exec_result = True
        cmd = ["docker",
               "compose",
               "-f",
               exe_file,
               "config",
               "--format",
               "json"]
        result = subprocess.Popen(cmd,
                                  cwd=exp_dir,
                                  stdout=subprocess.PIPE,
                                  text=True)
        jsons = result.stdout.read()
        config_loaded = json.loads(jsons)
        app_name = []
        for key in config_loaded["services"].keys():
            name = CONTAINER_NAME_NOT_SET
            if "container_name" in config_loaded["services"][key]:
                name = config_loaded["services"][key]["container_name"]
            app_name.append(key + "_" + name)

        cmd = ["docker", "compose", "-f", exe_file, "up", "-d"]
        result = subprocess.run(cmd, cwd=exp_dir,
                                capture_output=True, text=True)
        if result.returncode != 0:
            logging.error("Error: %s", result.stderr)
        logging.info("Container UP: %s", app_name)

        loop_end = False
        while True:
            cmd = ["docker",
                   "compose",
                   "-f", exe_file,
                   "ps",
                   "-a",
                   "--format",
                   '"{{.State}}"']
            result = subprocess.run(
                cmd, cwd=exp_dir, capture_output=True, text=True
            )
            if result.returncode != 0:
                logging.error("Error: %s", result.stderr)
            container_id_status = result.stdout
            if "running" not in container_id_status:
                cmd = ["docker",
                       "ps",
                       "-a",
                       "--format",
                       '"{{.Names}},{{.Status}}"']
                result = subprocess.run(
                    cmd, capture_output=True, text=True
                )
                if result.returncode != 0:
                    logging.error("Error: %s", result.stderr)
                container_status = result.stdout.replace('"', '')
                container_status_list = container_status.split("\n")
                for container_status in container_status_list:
                    if container_status == "":
                        loop_end = True
                        break
                    for app_key_name in app_name:
                        container_name = container_status.split(',')[0]
                        if container_name in app_key_name:
                            if "Exited (0)" in container_status:
                                logging.info(
                                    "Container Stopped: %s",
                                    container_status)
                            elif "Exited (137)" in container_status:
                                logging.info(
                                    "Container Killed: %s",
                                    container_status)
                                exec_result = False
                            else:
                                logging.info(
                                    "Container Error: %s",
                                    container_status)
                                exec_result = False
                    if loop_end:
                        break

            cmd = ["docker", "compose", "-f", exe_file, "logs", "-t"]
            with open(log_file, "wb") as f:
                result = subprocess.run(cmd,
                                        cwd=exp_dir,
                                        stdout=f,
                                        stderr=f)
            if result.returncode != 0:
                logging.error("Error: %s", result.stderr)
            time.sleep(3)

            if loop_end:
                break

        # write stdout/err to syslog (full version)
        cmd = ["docker", "compose", "-f", exe_file, "logs", "-t"]
        with open(log_file, "wb") as f:
            result = subprocess.run(cmd,
                                    cwd=exp_dir,
                                    stdout=f,
                                    stderr=f)
        if result.returncode != 0:
            logging.error("Error: %s", result.stderr)
        logging.info("created system log file at:%s", log_file)

        cmd = ["docker", "compose", "-f", exe_file, "down"]
        result = subprocess.run(cmd, cwd=exp_dir,
                                capture_output=True, text=True)
        if result.returncode != 0:
            logging.error("Error: %s", result.stderr)
        logging.info("Container DOWN: %s", app_name)

        for container_status in container_status_list:
            if (
                ("week" in container_status) or
                ("month" in container_status) or
                ("year" in container_status)
            ):
                container_name = container_status.split(',')[0]
                cmd = ["docker", "rm", container_name]
                result = subprocess.run(cmd, cwd=exp_dir,
                                        capture_output=True, text=True)
                if result.returncode != 0:
                    logging.error("Error: %s", result.stderr)
                logging.info("Container RM: %s", container_status)

        return exec_result, app_name

    def get_result(self, app_uid, obs_id):
        super().get_result(app_uid, obs_id)
        logging.info("Get container app result at %s ...", self.obs_dir)

        exe_files = []
        file_list = os.listdir(self.exp_dir)
        for filename in file_list:
            if (
                re.match(r'^\d{2}_.*\.yml$', filename) or
                re.match(r'^\d{2}_.*\.yaml$', filename)
            ):
                logging.info("Found config file : %s", filename)

        exe_files.sort()
        logging.info(exe_files)

        app_name = []
        for exe_file in exe_files:
            app_name_yml = read_docker_app(self.exp_dir, exe_file)
            app_name.append(app_name_yml)

        return app_name, self.toGround_real, self.toGround_arch


def read_docker_app(exp_dir, exe_file):
    cmd = ["docker",
           "compose",
           "-f",
           exe_file,
           "config",
           "--format",
           "json"]
    result = subprocess.Popen(cmd,
                              cwd=exp_dir,
                              stdout=subprocess.PIPE,
                              text=True)
    jsons = result.stdout.read()
    config_loaded = json.loads(jsons)
    app_name = []
    for key in config_loaded["services"].keys():
        name = CONTAINER_NAME_NOT_SET
        if "container_name" in config_loaded["services"][key]:
            name = (config_loaded["services"]
                    [key]
                    ["container_name"])
        app_name.append(key + "_" + name)
    return app_name


class NativeAppManager(AppManager):
    def get_app_info(self):
        super().get_app_info()

        deb_list = get_native_deb_list()
        deb_info_list = []
        for deb in deb_list:
            Package, Version, InstalledSize = get_package_info(deb)
            Hash = get_hash(deb)
            InstallTime = get_install_time(deb)
            deb_info = (f"{Package},\
                        {Version},\
                        {Hash},\
                        {InstallTime},\
                        {InstalledSize}")
            deb_info_list.append(deb_info)

        native_app_all = "\n".join(deb_info_list)

        return native_app_all

    def deploy_app(self, deploy_method, image_file, app_uid):
        super().deploy_app(deploy_method, image_file, app_uid)

        target = self.exp_dir + "/" + image_file
        logging.info("Image file %s deploying... ", target)

        cmd = ["sudo", "dpkg", "-i", "--instdir", self.exp_dir, target]
        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode != 0:
            logging.error("Error: %s", result.stderr)
        logging.info(result.stdout)
        if result.stdout != "":
            stdout = result.stdout.split("Setting up ")[1].split(" ")
            image_tag = (stdout[0]
                         + ":"
                         + stdout[1].replace("(", "").replace(")", ""))

            p1 = subprocess.Popen(
                ["sudo", "dpkg-deb", "--info", target], stdout=subprocess.PIPE)
            p2 = subprocess.Popen(
                ["grep", "Package:"], stdin=p1.stdout, stdout=subprocess.PIPE)
            p3 = subprocess.Popen(
                ["cut", "-d", " ", "-f3"], stdin=p2.stdout, stdout=subprocess.PIPE)
            p1.stdout.close()
            p2.stdout.close()
            output, error = p3.communicate()
            if p3.returncode != 0:
                logging.error("Error: %s", error)
            package_name = output.decode().strip()
            creation_time = get_install_time(package_name)

        if result.stderr != "":
            raise Exception(result.stderr)

        return image_tag, creation_time

    def execute_app(self, exp_dir, exe_file, log_file):
        super().execute_app()
        cmd = ["sh", exe_file]
        app_name = []
        sh_name = exe_file.split('_')[1].split('.')[0]
        app_name.append(sh_name)
        logging.info(app_name)
        result = subprocess.run(cmd,
                                cwd=exp_dir,
                                capture_output=True,
                                text=True)
        logging.info(result.stdout)
        logging.info(result.stderr)
        logging.info(result)
        if (result.returncode != 0) or (result.stderr != ""):
            return False, app_name
        return True, app_name

    def get_result(self, app_uid, obs_id):
        super().get_result(app_uid, obs_id)
        logging.info("Get native app result at %s ...", self.obs_dir)

        exe_files = []
        file_list = os.listdir(self.exp_dir)
        for filename in file_list:
            if re.match(r'^\d{2}_.*\.sh$', filename):
                logging.info("Found script file : %s", filename)
                exe_files.append(filename)

        exe_files.sort()
        logging.info(exe_files)

        app_name = []
        for exe_file in exe_files:
            app_name_sh = read_native_app(exe_file)
            app_name.append(app_name_sh)

        return app_name, self.toGround_real, self.toGround_arch


def get_native_deb_list():
    p1 = subprocess.Popen(
        ["dpkg-query", "-W", "-f=${Package}\n"],
        stdout=subprocess.PIPE)
    p2 = subprocess.Popen(
        ["grep", '^exp-[0-9a-fA-F][0-9a-fA-F]-'],
        stdin=p1.stdout,
        stdout=subprocess.PIPE)
    p1.stdout.close()
    output, error = p2.communicate()
    if p2.returncode != 0:
        logging.error("Error: %s", error)
    outputs = output.decode().split("\n")[:-1]
    return outputs


def get_package_info(package_name):
    p1 = subprocess.run(
        ["dpkg-query",
         "-W",
         "-f=${Package},${Version},${Installed-Size}",
         package_name],
        capture_output=True, text=True)
    if p1.returncode != 0:
        logging.error("Error: %s", p1.stderr)
    output = p1.stdout.strip()
    package_info = output.split(',')
    return package_info  # [Package, Version, InstalledSize]


def get_install_time(package_name):
    p1 = subprocess.Popen(
        ["stat",
         "-c",
         '%y',
         f"/var/lib/dpkg/info/{package_name}.list"],
        stdout=subprocess.PIPE)
    p2 = subprocess.Popen(
        ["xargs", "-I{}", "date", "-d", "{}", "-u", "+%Y-%m-%dT%H:%M:%S.%N%z"],
        stdin=p1.stdout,
        stdout=subprocess.PIPE)
    p1.stdout.close()
    output, error = p2.communicate()
    if p2.returncode != 0:
        logging.error("Error: %s", error)
    outputs = output.decode().strip()
    return outputs


def get_hash(package_name):
    md5sums_file = f"/var/lib/dpkg/info/{package_name}.md5sums"
    if os.path.exists(md5sums_file):
        with open(md5sums_file, 'r') as f:
            md5sums = f.readlines()
        concatenated_md5sums = ''.join(md5sums)
        combined_hash = hashlib.md5(
            concatenated_md5sums.encode()).hexdigest()
        return combined_hash
    else:
        return "N/A"


def read_native_app(exe_file):
    sh_name = exe_file.split('_')[1].split('.')[0]
    return [sh_name]
