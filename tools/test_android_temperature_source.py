#!/usr/bin/env python3
"""Compile the production thermal source classifier and check ambiguous power-supply zones."""
from pathlib import Path
import subprocess
import tempfile

root = Path(__file__).resolve().parents[1]
source = (root / 'runtime/platform/android.c').read_text()
start = source.index('static int temperature_source_score(')
body = source[start:source.index('\n}', start) + 2]
harness = '''#define _GNU_SOURCE
#include <assert.h>
#include <stdbool.h>
#include <string.h>
#include <strings.h>
''' + body + '''
int main(void) {
    assert(temperature_source_score("cpu-0-0", false) == 2);
    assert(temperature_source_score("SOC", false) == 0);
    assert(temperature_source_score("soc", true) == 1);
    assert(temperature_source_score("soc-thermal", false) == 1);
    assert(temperature_source_score("battery_soc", true) == 0);
    assert(temperature_source_score("cpu-battery", false) == 0);
    assert(temperature_source_score("skin", true) == 0);
    assert(temperature_source_score("charger-soc", false) == 0);
    return 0;
}
'''
with tempfile.TemporaryDirectory() as temp:
    src = Path(temp) / 'sensor.c'
    exe = Path(temp) / 'sensor'
    src.write_text(harness)
    subprocess.run(['cc', '-std=c11', '-Werror', str(src), '-o', str(exe)], check=True)
    subprocess.run([str(exe)], check=True)
