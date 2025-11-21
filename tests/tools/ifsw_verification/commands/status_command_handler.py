#!/usr/bin/python3
# coding: utf-8
# ----------------------------------------------------------------------
# Copyright 2025 Japan Aerospace Exploration Agency (JAXA)
# Licensed under the Apache License, Version 2.0 (see LICENSE for details).
# SPDX-License-Identifier: Apache-2.0
# ----------------------------------------------------------------------
""" 
# About 
- commandhandler for status commands
- parameter acquiring tool (get_status_params)
- execution function for each status command 

# Note
- you can detect timeouts for commanding 
- if not needed, enlarge COM_HANDLER_TIMEOUT
"""
# ---------------------------------------------------------------------------
# import libraries
# ---------------------------------------------------------------------------
import sys
import json
import numpy as np
import timeout_decorator
from timeout_decorator import TimeoutError
import BUSOBC_consts
from BUSOBC_consts import *
from mkJSON import *  # methods for response creation

# ---------------------------------------------------------------------------
# execution function
# ---------------------------------------------------------------------------
@timeout_decorator.timeout(COM_HANDLER_TIMEOUT, use_signals=False)
def EndGetTelemetry(response_code, telemetry, parameterCheck=False):
    if parameterCheck:
        return True

    print("Command executed : " + sys._getframe().f_code.co_name)    
    print("Telemetry:\n")
    for id in range(len(telemetry)):
        print(TELEMETRY_FIELDS[id] + ": " + str(telemetry[id]))
    return


@timeout_decorator.timeout(COM_HANDLER_TIMEOUT, use_signals=False)
def EndGetLogInfo(response_code, log, parameterCheck=False):
    if parameterCheck:
        return True
    print("Command executed : " + sys._getframe().f_code.co_name)
    return

@timeout_decorator.timeout(COM_HANDLER_TIMEOUT, use_signals=False)
def EndShutdown(response_code, parameterCheck=False):
    if parameterCheck:
        return True
    print("Command executed : " + sys._getframe().f_code.co_name)
    print("[AcceptedShutdown] Waiting disconnection by the client...")
    return

@timeout_decorator.timeout(COM_HANDLER_TIMEOUT, use_signals=False)
def EndPowerOnDevice(response_code, parameterCheck=False):
    if parameterCheck:
        return True
    print("Command executed : " + sys._getframe().f_code.co_name)
    if response_code == E_OK:
        print("[AcceptPowerOnDevice] device enabled (power-on). Now rebooting...")
    return

@timeout_decorator.timeout(COM_HANDLER_TIMEOUT, use_signals=False)
def EndRestoreOS(response_code, parameterCheck=False):
    if parameterCheck:
        return True
    print("Command executed : " + sys._getframe().f_code.co_name)
    
    return

@timeout_decorator.timeout(COM_HANDLER_TIMEOUT, use_signals=False)
def EndRestoreFile(response_code, parameterCheck=False):
    if parameterCheck:
        return True
    print("Command executed : " + sys._getframe().f_code.co_name)
    return

@timeout_decorator.timeout(COM_HANDLER_TIMEOUT, use_signals=False)
def EndDeployApp(response_code, deploy_method, image_file, app_uid, creation_time, parameterCheck=False):
    if parameterCheck:
        return True
    print("Command executed : " + sys._getframe().f_code.co_name)
    print("[EndDeploy] Loaded image: " + image_file)
    print("App UID: " + app_uid)
    print("Deploy method: " + deploy_method)
    print("Creation Time: " + creation_time)
    return

@timeout_decorator.timeout(COM_HANDLER_TIMEOUT, use_signals=False)
def EndGetAppInfo(response_code, deploy_method, all_image, parameterCheck=False):
    if parameterCheck:
        return True
    print("Command executed : " + sys._getframe().f_code.co_name)
    print("deploy_method : ", deploy_method)
    print("List of loaded images:\n" + all_image)
    return

@timeout_decorator.timeout(COM_HANDLER_TIMEOUT, use_signals=False)
def EndGetFile(response_code, config_result, parameterCheck=False):
    if parameterCheck:
        return True
    print("Command executed : " + sys._getframe().f_code.co_name)
    print("[PutFile] config file info : \n", config_result)
    return


@timeout_decorator.timeout(COM_HANDLER_TIMEOUT, use_signals=False)
def EndExecuteApp(response_code, app_name, app_uid, obs_id, real_result, arch_result, parameterCheck=False):
    if parameterCheck:
        return True
    print("Command executed : " + sys._getframe().f_code.co_name)
    print("[EndApp] Container name: ", app_name)
    print("App UID: " + app_uid)
    print("Obs ID: " + obs_id)
    print("Real result directory: ", real_result)
    print("Arch result directory: ", arch_result)
    return


@timeout_decorator.timeout(COM_HANDLER_TIMEOUT, use_signals=False)
def EndGetAppResult(response_code, app_name, app_uid, obs_id, real_result, arch_result, parameterCheck=False):
    if parameterCheck:
        return True
    print("Command executed : " + sys._getframe().f_code.co_name)
    print("[PutAppResult] Container name: ", app_name)
    print("App UID: " + app_uid)
    print("Obs ID: " + obs_id)
    print("Real result directory: ", real_result)
    print("Arch result directory: ", arch_result)
    return

@timeout_decorator.timeout(COM_HANDLER_TIMEOUT, use_signals=False)
def EndMoveFile(response_code, app_uid, file_path, parameterCheck=False):
    if parameterCheck:
        return True
    print("Command executed : " + sys._getframe().f_code.co_name)
    print("app_uid : " + app_uid)
    print("file info : \n" + file_path)
    return


@timeout_decorator.timeout(COM_HANDLER_TIMEOUT, use_signals=False)
def EndNotifyGetFile(response_code, path, parameterCheck=False):
    if parameterCheck:
        return True
    print("Command executed : " + sys._getframe().f_code.co_name)
    print("path : " + path)
    return


@timeout_decorator.timeout(COM_HANDLER_TIMEOUT, use_signals=False)
def EndGetDirectoryList(response_code, path, contents, parameterCheck=False):
    if parameterCheck:
        return True
    print("Command executed : " + sys._getframe().f_code.co_name)
    print("--- Got directory info: " + path + " ---")
    print(contents)
    print("---------------------------------------------------")
    return


@timeout_decorator.timeout(COM_HANDLER_TIMEOUT, use_signals=False)
def EndDeleteFile(response_code, target, parameterCheck=False):
    if parameterCheck:
        return True
    print("Command executed : " + sys._getframe().f_code.co_name)
    if target == "":
        target = "No file"
    print(target + " is removed.")
    return

@timeout_decorator.timeout(COM_HANDLER_TIMEOUT, use_signals=False)
def EndExecuteCommand(response_code, path, contents, parameterCheck=False):
    if parameterCheck:
        return True
    print("Command executed : " + sys._getframe().f_code.co_name)
    print("Result of execute command path:\n", path)
    print("Result of execute command contents:\n", contents)
    return


# ---------------------------------------------------------------------------
# status command table definition
# ---------------------------------------------------------------------------
status_commandTBL = {
    0x80: EndGetTelemetry,
    0x81: EndGetLogInfo,
    0x82: EndShutdown,
    0x90: EndPowerOnDevice,
    0x91: EndRestoreOS,
    0x92: EndRestoreFile,
    0xA1: EndDeployApp,
    0xA2: EndGetAppInfo,
    0xA4: EndGetFile,
    0xA5: EndExecuteApp,
    0xA7: EndGetAppResult,
    0xE0: EndMoveFile,
    0xE1: EndNotifyGetFile,
    0xE2: EndGetDirectoryList,
    0xE3: EndDeleteFile,
    0xF0: EndExecuteCommand,
}

# ---------------------------------------------------------------------------
# parameter acquiring tool
# ---------------------------------------------------------------------------
def get_status_params(fbytes):
    dty = np.dtype(COMMAND_STRUCT)
    chunk = np.frombuffer(fbytes, dtype=dty, count=1)
    header = chunk[0]
    command_sequenceID = header[5]
    command_code = header[7]
    json_txt_size = header[4]

    chunk = fbytes[HEADER_SIZE : HEADER_SIZE + json_txt_size].decode("utf-8")
    print("Received status command (json): \n", chunk)

    try:
        loads = json.loads(chunk)
        args = []
        if not loads["parameter"]:
            return command_sequenceID, command_code, args
        for item in loads["parameter"]:
            key, val = item.popitem()
            args.append(val)
        print("Args to be passed: ", args)
        return command_sequenceID, command_code, args
    except Exception as e:
        return command_sequenceID, command_code, []


# ---------------------------------------------------------------------------
# hanler for status commands 
# ---------------------------------------------------------------------------
def status_command_handler(clientsocket):
    print("Status Command Handler Started.")
    UINT32_MAXSIZE = 0xFFFFFFFFFFF
    while True:
        try:
            print("**********************************************************")
            # receive status commands
            dty = np.dtype(COMMAND_STRUCT)
            file = b""
            while True:
                recved = clientsocket.recv(MAX_RECEIVE_LENGTH)
                if file == b"":  # read header
                    chunk = np.frombuffer(recved, dtype=dty, count=1)
                    header = chunk[0]
                    filesize_all = header[4] + HEADER_SIZE
                    # check data size
                    if header[4] > UINT32_MAXSIZE:
                        raise Exception(f"Over max data size. Max size is {UINT32_MAXSIZE} bytes while data size is {header[4]} bytes.")
                file += recved
                if len(file) == filesize_all:
                    break                  # finish receiving
            command_sequenceID, command_code, args = get_status_params(file)
            # check the command code
            if command_code not in status_commandTBL.keys():
                response = (
                    "SERVER > [ERROR] Undefined Command ID. Command not executed. Command ID: "
                    + "{:#04x}".format(command_code)
                )
                exJSON = create_response(command_sequenceID, response, command_code, ER_UNDEF_ID)
                clientsocket.sendall(exJSON)
                BUSOBC_consts.response_sequence_id += 1
                continue

            # patameter check
            if not status_commandTBL[command_code](*args, True):
                response = (
                    "SERVER > [ERROR] Ill parameter detected. Command not executed. Command ID: "
                    + "{:#04x}".format(command_code)
                )
                exJSON = create_response(command_sequenceID, response, command_code, ER_COMMAND_EXE)
                clientsocket.sendall(exJSON)
                BUSOBC_consts.response_sequence_id += 1
                continue

        except Exception as e:
            print("[ERROR] Exception: \n", e)
            response = (
                "SERVER > [ERROR] Error while analyzing command. Command ID: "
                + "{:#04x}".format(command_code)
            )
            exJSON = create_response(command_sequenceID, response, command_code, ER_COMMAND_EXE)
            clientsocket.sendall(exJSON)
            BUSOBC_consts.response_sequence_id += 1
            continue

        # コマンド受領成功 send response to client
        response = "SERVER > Command accepted. Command ID: " + "{:#04x}".format(
            command_code
        )
        exJSON = create_response(command_sequenceID, response, command_code)
        clientsocket.sendall(exJSON)
        BUSOBC_consts.response_sequence_id += 1

        try:  # execute command
            print("response code :", args[0])
            ret = status_commandTBL[command_code](*args)
        except TimeoutError:
            print("[ERROR] Timeout has occurred.")
            continue
        except Exception as e:
            print("[ERROR] Exception: \n", e)
            continue
