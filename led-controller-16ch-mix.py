# With 1k pull up resistors enabled LEDs are off on power up
#
# Other modules
import math
import time
import numpy

# Breakouts initialization sequence is:
# - initialize BLINKA
# - initialize I2C in MCP2221
# - initialize GPIO
# - initialize DACs
#
# set OS environment variable
from signal import CTRL_BREAK_EVENT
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

# initialise current sensor
import adafruit_ina228

ina228 = adafruit_ina228.INA228(i2c)

# Initialize RTC
# RTC clock
# Supports hw triggers and programmable alarms
import adafruit_ds3231
import time
days = ("Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday")

ds3231 = adafruit_ds3231.DS3231(i2c)
ds3231.datetime = time.struct_time((2026, 11, 12, 1, 56, 0, 3, -1, -1))

import digitalio
# GPIO pins of MCP2221A
# common ground with USB, used to drive optocouplers
# no direct connection used as the MCP2221A is not isolated from host PC
# e.g. as a camera shutter trigger
trigger0 = digitalio.DigitalInOut(board.G0)
trigger0.direction = digitalio.Direction.OUTPUT
trigger1 = digitalio.DigitalInOut(board.G1)
trigger1.direction = digitalio.Direction.OUTPUT
trigger0.value = False
trigger1.value = False

### End hardware support initialization

### Constants and functions

# With 1 kOhm pull ups (dip switches ON)
# We use iodir instead of gpio to control output
# by changing between input (high resistance) for HI signal = LEDs off
# and output to sink current to ground for LOW signal = LEDs on.
# - This type of ensures that LEDs are off at power or if controller is
#   not connected.
# - This is a must if the LED's maximum current is less than the maximum
#   the driver can provide.
#
# set the state of pins in block by Port by setting
# registers in the MCP23017 
#  --- writing to registers for Ports A and B
#  mcp_dio.iodira = 0x00
#  mcp_dio.iodirb = 0x00
#  --- writing all bits to the register at once
#  - set all pins to OUTPUT direction
# display default state
# format(mcp_dio.iodir, "019_b")
# Control both ports simultaneously, one bit per GPIO pin
# Best approach as we can switch ON/OFF multiple bits in one operation
# such as enabling a predefined set of LED channels 
channel_on = [0b1111_1111_1111_1110,
              0b1111_1111_1111_1101,
              0b1111_1111_1111_1011,
              0b1111_1111_1111_0111,
              0b1111_1111_1110_1111,
              0b1111_1111_1101_1111,
              0b1111_1111_1011_1111,
              0b1111_1111_0111_1111,
              0b1111_1110_1111_1111,
              0b1111_1101_1111_1111,
              0b1111_1011_1111_1111,
              0b1111_0111_1111_1111,
              0b1110_1111_1111_1111, # FR
              0b1101_1111_1111_1111,
              0b1011_1111_1111_1111,
              0b0111_1111_1111_1111]

chn_FR_on = channel_on[12]

all_off = 0b1111_1111_1111_1111
all_on =  0b0000_0000_0000_0000
low_power_on = 0b0000_0000_0000_1111
high_power_on = 0b1111_1111_1111_1100

def print_channels():
    format(mcp_dio.iodir, "019_b")
    
def one_channel_on(chn):
    chn = round(chn)
    if chn < 0 | chn > 15 :
      print("Bad channel", chn)
    else:
      mcp_dio.iodir = channel_on[chn]
    print_channels()

def one_channel_toggle(chn):
    chn = round(chn)
    if chn < 0 | chn > 15 :
      print("Bad channel", chn)
    else:
      mcp_dio.iodir = iodir ^ channel_on[chn]
    print_channels()

def all_channels_on():
    mcp_dio.iodir = all_on
    print_channels()

def all_channels_off():
    mcp_dio.iodir = all_off
    print_channels()

# CC dimming uses two DAC6578 DACs to generate a voltage in 0 V to 5 V
# 0 V -> full power; 5 V zero power
# The DAC has 10 bit resolution, but the module that controls it
# takes values in 0 to 65535 as if it supported 32 bit
#
# In the code we use values in 0..1 to set the dimming, with both a master
# dimmer value and a per channel value such that:
# round(dim_master * dim_channel * 65535) is used for setting the dimming
#
dim_master = 0
dim_channel = numpy.tile(1, 16)

def set_chn_dimming(chn, value):
    """Set dimming chn in [0..15], value in [0..1]"""
    chn = round(chn)
    if value > 1:
        value = 1
    elif value < 0:
        value = 0
    val = round(65535 * (1 - value))
    if chn < 0 | chn > 15 :
      print("Bad channel ", chn)
    elif chn < 8:
        dac1.channels[chn].value = val
    else:
        dac2.channels[chn - 8].value = val

def print_chn_dimming(chn):
    """Get dimming chn in [0..15], value in [0..1]"""
    chn = round(chn)
    if chn < 0 | chn > 15 :
      print("Bad channel ", chn)
    elif chn < 8:
      print(f"dim[{chn}] = {(1 - dac1.channels[chn].value / 65535):.2f}")
    else:
      print(f"dim[{chn}] = {(1 - dac2.channels[chn - 8].value / 65535):.2f}")

def set_all_dimming(master_value, channel_values):
    if channel_values.size == 1:
        channel_values = numpy.tile(channel_values, 16)
    elif channel_values.size != 16:
        print("Channel values must have length 16")
    values = master_value * channel_values
    print(values)
    for chn in range(15):
        set_chn_dimming(chn, values[chn])

# Report power used
def print_raw_power():
    print(f"At drivers: {ina228.current:.3f} A, {ina228.bus_voltage:.2f} V, {ina228.power:.2f} W")

idle_power = ina228.power
def print_LEDs_power():
    print(f"LEDs power: {(ina228.power - idle_power):.2f} W")

def print_temperature():
    print(f"Temperature: {ina228.die_temperature:.2f} °C")

### TEST
all_channels_off()
# idle power
print_raw_power()
print_LEDs_power()
print_temperature()

# set all dimming to 100%
set_all_dimming(1, numpy.tile(1, 16))
# set_all_dimming(1, numpy.tile(0.1, 16))
# switch-on one channel in 4..15 at a time
STEP_DELAY = 1 # steps length in seconds
for chn in range(11):
    chn = chn + 4
    print("Channel: ", chn)
    one_channel_on(chn)
    print_LEDs_power()
    time.sleep(STEP_DELAY)

all_channels_off()
set_all_dimming(1, numpy.tile(0.1, 16)) # dim down to 20%
all_channels_on()
print_LEDs_power()
all_channels_off()

### Setup treatments
# balanced dimming across channels
dim_balanced = numpy.array([0, 0, 0, 0,
                            0.46, 0.48, 0.35, 0.3,
                            0.5, 1.0, 0.92, 0.42,
                            0.5, 0.25, 0.27, 0.37])

### Channel sets for treatments
chn_ctrl = 0b0000_0000_0000_1111
chn_treaA = 0b0001_0000_0000_1111 # no FR
chn_treaB = 0b0001_0000_0011_1111 # no UVA, no FR
chn_treaC = 0b0001_0000_1100_1111 # no blue, no FR
chn_treaD = 0b0001_0111_0000_1111 # no green, no FR
chn_treaE = 0b1001_1000_0000_1111 # no short red, no FR
chn_treaF = 0b0111_0000_0000_1111 # no short red, no FR
chn_treaG = 0b1111_1000_0000_1111 # no red, no FR

chn_PS1 = 0b1011_1101_0111_1111 # high PQ redox state
chn_PS2 = 0b1111_0110_1011_1111 # low PQ redox state
chn_PSx = 0b0101_1011_1111_1111 # medium PQ redox state

master_dim_ctrl = 1/3
master_dim_treaA = 1/3
master_dim_treaB = 1/3
master_dim_treaC = 1/3
master_dim_treaD = 1/3


dac1.clear_codes # show supported value
dac1.clear_code = "ZERO" # One of "ZERO", "MID", "FULL", or "NOP"
dac2.clear_code = "ZERO"
dac1.reset()
dac2.reset()

## clock
t = ds3231.datetime
print(f"The date is {days[int(t.tm_wday)]} {t.tm_year}-{t.tm_mon}-{t.tm_mday}")
print(f"The time is {t.tm_hour}:{t.tm_min:02}:{t.tm_sec:02}")

ds3231.temperature

ds3231.alarm1_status
ds3231.alarm1_interrupt
ds3231.alarm1

ds3231.alarm2_status
ds3231.alarm2_interrupt
ds3231.alarm2

### test dimming

one_channel_on(12) # FR

set_chn_dimming(12, 1)
all_channels_off()

###  get max power
set_all_dimming(1, numpy.tile(1, 16))
one_channel_on(15)
all_channels_off()
 
### balanced for Q total
all_channels_off()
set_all_dimming(0.4, dim_balanced)
all_channels_on()
print_LEDs_power()

one_channel_on(15)
print_chn_dimming(15)
set_chn_dimming(15, 0.37 * 0.4)
print_LEDs_power()

one_channel_on(0)
print_chn_dimming(0)
set_chn_dimming(0, 0.35)
print_raw_power()
print_LEDs_power()
all_channels_off()
