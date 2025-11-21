#==============================================================================
# Copyright 2025 Japan Aerospace Exploration Agency (JAXA)
#
# This file is part of [Your Project Name].
#
# Licensed under the Apache License, Version 2.0 (see LICENSE for details).
# SPDX-License-Identifier: Apache-2.0
#==============================================================================
KDIR := /lib/modules/$(shell uname -r)/build
PWD := $(shell pwd)
obj-m := shutdown_request.o

.PHONY: all clean install
all:
	make -C $(KDIR) M=$(PWD) modules

clean:
	make -C $(KDIR) M=$(PWD) clean

install:
	make -C $(KDIR) M=$(PWD) modules_install
	depmod -A
