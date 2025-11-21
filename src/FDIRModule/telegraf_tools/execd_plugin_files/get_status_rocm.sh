#!/bin/bash
# ----------------------------------------------------------------------
# Copyright 2025 Japan Aerospace Exploration Agency (JAXA)
# Licensed under the Apache License, Version 2.0 (see LICENSE for details).
# SPDX-License-Identifier: Apache-2.0
# ----------------------------------------------------------------------

ROCM_SMI=/opt/rocm/bin/rocm-smi

while true; do
    read -r line
    DUMP=`${ROCM_SMI} -o -l -m -M  -g -c -t -u -i -f -p -P -s -S -v --showreplaycount --showpids --showdriverversion --showmemvendor --showfwinfo --showproductname --showserial --showuniqueid --showbus --showpendingpages --showpagesinfo --showretiredpages --showunreservablepages --showmemuse --showvoltage --showtopo --showtopoweight --showtopohops --showtopotype --showtoponuma --showmeminfo all 2> /dev/null`
    GTT_TOTAL=`echo -e "${DUMP}" | grep "GTT Total Memory" | cut -f 3 --delimiter=:`
    GTT_USED=`echo -e "${DUMP}" | grep "GTT Total Used Memory" | cut -f 3 --delimiter=:`

    echo "amd_rocm gttmem_total=${GTT_TOTAL# }i"
    echo "amd_rocm gttmem_used=${GTT_USED# }i"
done
