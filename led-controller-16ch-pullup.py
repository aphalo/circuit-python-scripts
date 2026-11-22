# With 1k pull up resistors enabled LEDs are off on power up
#
# Sequence is thus:
# - initialize BLINKA
# - initialize I2C in MCP2221
# - initialize GPIO
# - initialize DACs
#
# set OS environment variable
import os; os.environ["BLINKA_MCP2221"] = "1"

# boards attached
import board
# list supported features in attached "board"

dir(board)

board.board_id
board.board_module
board.__version__
print(board.__doc__)

# HID devices
import hid
# lists HID devices, including mice, keyboards and the MCP2221A breakout
# the MCP2221A is seen by the OS as a HID (human interface device)
hid.enumerate()

# import the necessary modules and initialize the I2C bus
device = hid.device()
device.open(0x04D8, 0x00DD)

i2c = board.I2C()

## BOARDS attached through I2C
# isolated I2C link, separate power supply, common ground with LED drivers
#
# GPIO expansion MCP23017 (16 GPIO)
# switches LED channels on/off, or possibly implement very low frequency PWM/pulses
from adafruit_mcp230xx.mcp23017 import MCP23017
mcp_dio = MCP23017(i2c)
mcp_dio.__module__

# 2 DACs DAC6578 (or DAC7568) with 8 outputs each
# 
import adafruit_dacx578 

# Initialize DACs (defaults to 12 bit (=4090) for DAC7578)
# We use DAC6578 that supports 10 bit (=1024) 
# but code works as if 16 bit (=65535) was supported.
dac1 = adafruit_dacx578.DACx578(i2c, 0x4C, 10) 
dac2 = adafruit_dacx578.DACx578(i2c, 0x48, 10)

### End initialization

# GPIO pins of MCP2221A
# common ground with USB, used to drive optocouplers
# no direct connection  used as the MCP2221A is not isolated from host PC
# e.g. as a camera shutter trigger
import digitalio
trigger0 = digitalio.DigitalInOut(board.G0)
trigger0.direction = digitalio.Direction.OUTPUT
trigger1 = digitalio.DigitalInOut(board.G1)
trigger1.direction = digitalio.Direction.OUTPUT
trigger0 = False
trigger1 = False

# With 1 kOhm pull ups (dip switches ON)
# We use iodir instead of gpio to control output
# by changing between input (high resistance) for HI signal = LEDs off
# and output to sink current to ground for LOW signal = LEDs on.
# - This type of ensures that LEDs are off at power or if controller is
#   not connected.
# - This is a must if the LED's maximum current is less than the maximum
#   the driver can provide.
# set the state of pins in block by Port by setting
# registers in the MCP23017 
#  --- writing to registers for Ports A and B
#  mcp_dio.iodira = 0x00
#  mcp_dio.iodirb = 0x00
#  --- writing all bits to the register at once
#  - set all pins to OUTPUT direction
format(mcp_dio.iodir, "016b")
# Control both ports simultaneously, one bit per GPIO pin
# Best approach as we can switch ON/OFF multiple bits in one operation
# such as enabling a predefined set of LED channels 
mcp_dio.iodir = 0x0000 # all LEDs on
format(mcp_dio.iodir, "016b")
mcp_dio.iodir = 0xFFFF # all LEDs off
format(mcp_dio.iodir, "016b") # read and print current state of GPIOs

mcp_dio.iodir = 0b0000_0000_0000_0011 # channels 0 and 1 off, all others on
format(mcp_dio.iodir, "016b")
mcp_dio.iodir = 0b1111_1111_1111_1101 # channel 1 on, all others off
format(mcp_dio.iodir, "016b")

mcp_dio.iodir = 0b1111_1111_1111_1111 # all off
format(mcp_dio.iodir, "016b")
mcp_dio.iodir = mcp_dio.iodir ^ 0b0000_0000_0000_0010 # toggle channel 1
format(mcp_dio.iodir, "016b")
mcp_dio.iodir = mcp_dio.iodir | 0b0000_0000_0000_0010 # switch off channel 1
format(mcp_dio.iodir, "016b")

mcp_dio.iodir = mcp_dio.iodir ^ 1 << 1 # toggle channel 1
format(mcp_dio.iodir, "016b")
mcp_dio.iodir = mcp_dio.iodir ^ 1 << 0 # toggle on channel 0
format(mcp_dio.iodir, "016b")

dac1.clear_codes # show supported value
dac1.clear_code = "MID" # One of "ZERO", "MID", "FULL", or "NOP"
dac2.clear_code = "MID"
dac1.reset()
dac2.reset()

chn = 6
dac1.channels[chn].value = round(0) # dimmed 100%
dac1.channels[chn].value = round(65535 * 0.05) # dimmed 95%
dac1.channels[chn].value = round(65535 * 0.1) # dimmed 90%
dac1.channels[chn].value = round(65535 * 0.2) # dimmed 80%
dac1.channels[chn].value = round(65535 * 0.25) # dimmed 75%
dac1.channels[chn].value = round(65535 / 2) # dimmed 50%
dac1.channels[chn].value = round(65535 * 0.75) # dimmed 25%
dac1.channels[chn].value = round(65535 * 0.85) # dimmed 15%
dac1.channels[chn].value = round(65535 * 0.9) # dimmed 10%
dac1.channels[chn].value = round(65535 * 0.95) # dimmed 5% (non-linear)
# dac1.channels[chn].value = round(65535 * 0.97) # dimmed 3% UNSTABLE!!
# dac1.channels[chn].value = round(65535 * 0.98) # dimmed 2% UNSTABLE!!
dac1.channels[chn].value = round(65535) # dimmed 0%

chn = 1
dac2.channels[chn].value = round(0) # dimmed 100%
dac2.channels[chn].value = round(65535 * 0.05) # dimmed 95%
dac2.channels[chn].value = round(65535 * 0.1) # dimmed 90%
dac2.channels[chn].value = round(65535 * 0.2) # dimmed 80%
dac2.channels[chn].value = round(65535 * 0.25) # dimmed 75%
dac2.channels[chn].value = round(65535 / 2) # dimmed 50%
dac2.channels[chn].value = round(65535 * 0.75) # dimmed 25%
dac2.channels[chn].value = round(65535 * 0.85) # dimmed 15%
dac2.channels[chn].value = round(65535 * 0.9) # dimmed 10%
dac2.channels[chn].value = round(65535 * 0.95) # dimmed 5% (non-linear)
# dac2.channels[chn].value = round(65535 * 0.97) # dimmed 3% UNSTABLE!!
# dac2.channels[chn].value = round(65535 * 0.98) # dimmed 2% UNSTABLE!!
dac2.channels[chn].value = round(65535) # dimmed 0%

import math
import time

MAX_VALUE = 65535  # 16-bit value but resolution is 10 bit = 1024, 
ch_dimm = (1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1)
global_dim = 0

# values should be integers in 0..65535 round() must be called to convert floats
for channel_num in range(8):
    dac1.channels[channel_num].value = round((1 - global_dim * ch_dimm[channel_num]) * MAX_VALUE)
    dac2.channels[channel_num].value = round((1 - global_dim * ch_dimm[channel_num + 8]) * MAX_VALUE)

# The current value of the DAC register can be read
for channel_num in range(8):print(dac1.channels[channel_num].value)
    print(dac2.channels[channel_num].value)
 
# RTC clock
# Supports hw triggers and programmable alarms

import adafruit_ds3231
import time
days = ("Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday")

ds3231 = adafruit_ds3231.DS3231(i2c)
ds3231.datetime    
ds3231.datetime = time.struct_time((2026, 9, 22, 18, 26, 0, 1, -1, -1))

t = ds3231.datetime
print(f"The date is {days[int(t.tm_wday)]} {t.tm_mday}/{t.tm_mon}/{t.tm_year}")
print(f"The time is {t.tm_hour}:{t.tm_min:02}:{t.tm_sec:02}")

ds3231.temperature

ds3231.alarm1_status
ds3231.alarm1_interrupt
ds3231.alarm1

ds3231.alarm2_status
ds3231.alarm2_interrupt
ds3231.alarm2
