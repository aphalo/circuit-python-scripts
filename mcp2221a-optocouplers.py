# Breakouts initialization sequence is:
# - initialize BLINKA
# - initialize I2C in MCP2221
# - initialize GPIO
# - initialize DACs
#
# set OS environment variable
from signal import CTRL_BREAK_EVENT
import os; os.environ["BLINKA_MCP2221"] = "1"

import time

# USB boards attached
import board

import digitalio
# GPIO pins of MCP2221A
# common ground with USB, here used to drive optocouplers
# no direct connection used as the MCP2221A is not isolated from host PC

# e.g. as a camera shutter trigger using TRS 2.5mm
#  AQW212EH bidirectional MOSFET 2 channel SSR 
#  GPIO at G0 and G1 wired to pins 1 and 3

# common to both switches to "shield" (ground of stereo signal)
# "half press", connected "ring" of TRS (R = right stereo channel)
trigger0 = digitalio.DigitalInOut(board.G0)
trigger0.direction = digitalio.Direction.OUTPUT
# "full press", connected "tip" of TRS (L = left stereo channel)
trigger1 = digitalio.DigitalInOut(board.G1)
trigger1.direction = digitalio.Direction.OUTPUT

# For the OM-1 Mk-1 even the fastest possible contact closure is long enough
# to triggers the camera shutter.shutter
# the AQW212EH has maximum turn-on- and turn-off time of 4 ms and 1 ms 
def shutter(duration_s = 0.005, delay_s = 0):
       """Trigger camera shutter, closing only 'full-press' contact"""
       time.sleep(delay_s)
       trigger1.value = True
       if duration_s > 0:
        time.sleep(duration_s)
       trigger1.value = False

def half_and_shutter(duration_s = 0.005, prefocus_s = 0.1):
       """Trigger camera shutter, closing first 'half-press' contact followed by 'full-press' contact"""
       trigger0.value = True
       time.sleep(prefocus_s)
       trigger1.value = True
       time.sleep(duration_s)
       trigger1.value = False
       trigger0.value = False

shutter()
shutter(1, 5)

half_and_shutter(0)
half_and_shutter(1, 5)
