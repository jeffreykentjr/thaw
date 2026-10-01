#!/bin/bash
cd "$(dirname "$0")"
until [ -f stage2_done.log ]; do sleep 300; done
grep -h "outcome=" */runner.log
