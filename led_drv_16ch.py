# Expects 1 kOhm pull ups (dip switches ON) to GPIO
# With pull-ups, iodir instead of gpio controls channels ON/OFF
# by changing between input (high resistance, enabled on power up) 
# for HI signal (= LEDs off) and output to sink current to ground 
# for LOW signal (= LEDs on).
# - This approach ensures that LEDs are off at power-on or if controller is
#   not connected to the dimmer board.
# - This is a must if the LED's absolute maximum current is less than 
#   the maximum current the driver can provide.

# Initialization sequence for software and hardware
# - initialize BLINKA
# - initialize I2C in MCP2221
# - initialize GPIO
# - initialize DACs
# - initialize PWM (optional)
# - initialize RTC (optional)
# - initialize power sensor (optional)
#
# set OS environment variable
from time import sleep
from signal import CTRL_BREAK_EVENT
import os; os.environ["BLINKA_MCP2221"] = "1"

# Other modules
import time
import numpy

# boards attached
import board

import hid
# lists HID devices, including mice, keyboards and the MCP2221A breakout
# the MCP2221A is seen by the OS as a HID (human interface device)
# hid.enumerate()
# import the necessary modules and initialize the I2C bus
device = hid.device()
device.open(0x04D8, 0x00DD)

import digitalio
# GPIO pins of MCP2221A
# common ground with USB, use only through optocouplers!
# avoid direct connection as the MCP2221A is not isolated from host PC
#   could be used to switch power to all drivers with a photo-MOSFET
#   could be used with a solid state relay to trigger a camera shutter
trigger0 = digitalio.DigitalInOut(board.G0)
trigger0.direction = digitalio.Direction.OUTPUT
trigger1 = digitalio.DigitalInOut(board.G1)
trigger1.direction = digitalio.Direction.OUTPUT
trigger0.value = False
trigger1.value = False

# I2C bus of MCP2221A
i2c = board.I2C()

## I2C bus
# I2C link optically isolated from USB host
# separate power supply, common ground with LED drivers

# GPIO expansion MCP23017 (16 GPIO)
# switches LED channels on/off, or possibly implement very low frequency PWM/pulses
from adafruit_mcp230xx.mcp23017 import MCP23017
mcp_dio = MCP23017(i2c)

# 2 DACs DAC6578 (or DAC7568) with 8 outputs each
# control of CC dimming 0..5 V
import adafruit_dacx578 
# Initialize DACs (defaults to 12 bit (=4090) for DAC7578)
# We use DAC6578 that supports 10 bit (=1024) 
# but code works as if 16 bit (=65535) was supported.
dac1 = adafruit_dacx578.DACx578(i2c, 0x4C, 10) 
dac2 = adafruit_dacx578.DACx578(i2c, 0x48, 10)

# PWM dimming with PCA9685
import adafruit_pca9685
pca = adafruit_pca9685.PCA9685(i2c)

# initialise current and voltage sensor
# Single channel sensor at input to driver boards
import adafruit_ina228
ina228 = adafruit_ina228.INA228(i2c)

# Initialize RTC
# RTC clock
# Supports hw triggers and programmable alarms
import adafruit_ds3231
ds3231 = adafruit_ds3231.DS3231(i2c)
days = ("Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday")

### End hardware support initialization

### Constants and functions

# Control of both ports simultaneously, as one bit per GPIO pin
# Best approach as we can switch ON/OFF multiple bits in one operation
# such as enabling a predefined set of LED channels 
all_off = 0b1111_1111_1111_1111
all_on =  0b0000_0000_0000_0000
low_power_on = 0b0000_0000_0000_1111
high_power_on = 0b1111_1111_1111_1100
# Single channel constants
one_on = [
    0b1111_1111_1111_1110,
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
    0b1110_1111_1111_1111,
    0b1101_1111_1111_1111,
    0b1011_1111_1111_1111,
    0b0111_1111_1111_1111,
]

one_off = [
    0b0000_0000_0000_0001,
    0b0000_0000_0000_0010,
    0b0000_0000_0000_0100,
    0b0000_0000_0000_1000,
    0b0000_0000_0001_0000,
    0b0000_0000_0010_0000,
    0b0000_0000_0100_0000,
    0b0000_0000_1000_0000,
    0b0000_0001_0000_0000,
    0b0000_0010_0000_0000,
    0b0000_0100_0000_0000,
    0b0000_1000_0000_0000,
    0b0001_0000_0000_0000,
    0b0010_0000_0000_0000,
    0b0100_0000_0000_0000,
    0b1000_0000_0000_0000,
    ]

# Functions
def print_all_state():
    """Display the current state of all channels: 0 = ON, 1 = OFF."""
    print(format(mcp_dio.iodir, "019_b"))
    
def set_all_on():
    """Enable all channels OFF -> ON or ON -> ON."""
    mcp_dio.iodir = all_on
    print_all_state()

def set_all_off():
    """Disable all channels ON -> OFF or OFF -> OFF."""
    mcp_dio.iodir = all_off
    print_all_state()

def set_chn_on(chn):
    """Switch ON a single channel and switch-OFF all others."""
    chn = round(chn)
    if chn < 0 | chn > 15 :
      print("Bad channel", chn)
    else:
      mcp_dio.iodir = one_on[chn]
    print_all_state()

def set_chn_off(chn):
    """Switch OFF a single channel and switch-ON all others."""
    chn = round(chn)
    if chn < 0 | chn > 15 :
      print("Bad channel", chn)
    else:
      mcp_dio.iodir = one_off[chn]
    print_all_state()

def set_all_state(chn_bits = all_off):
    """Enable/disable channels based on bits: 0 = ON, 1 = OFF."""
    if chn_bits < all_on | chn_bits > all_off :
      print("Bad channel bits!")
    else:
      mcp_dio.iodir = chn_bits
    print_all_state()

def toggle_chn(chn):
    """Toggle a single channel ON -> OFF or OFF -> ON."""
    chn = round(chn)
    if chn < 0 | chn > 15 :
      print("Bad channel", chn)
    else:
      mcp_dio.iodir = mcp_dio.iodir ^ one_on[chn]
    print_all_state()

## PWM dimming with PCA9685
def set_PWM_freq(freq=200) :
    """Set the PWM dimming freq in Hz [24..1526] shared by all channels."""
    if (freq > 1526):
        print("freq > PCA9685 max spec! using 1526 Hz.")
        freq = 1526
    if (freq < 24):
        print("freq < PCA9685 min spec! using 24 Hz.")
        freq = 24
    pca.frequency = freq

def set_chn_PWM_duty(chn, master_value, value):
    """Set the PWM dimming duty cycle [0..1] of one channel [0..15]."""
    if (value > 1):
        print(f"PWM duty cycle too high: {value} set to 1")
        value = 1
    if (value < 0):
        print(f"PWM duty cycle too low: {value} set to 0")
        value = 0
    value = round(value * value)
    led_channel = pca.channels[chn]
    led_channel.duty_cycle(value)

def set_all_PWM_duty(master_value, values):
    """Set the PWM dimming duty cycle of all channels [0..15] to the product of master_value [0..1] and channel_values [0..1]."""
    if values.size == 1:
        values = numpy.tile(values, 16)
    elif values.size != 16:
        print("Channel values must have length 16")
    values = master_value * values
    print(values)
    for chn in range(15):
        set_chn_PWM_duty(chn, values[chn])

# CC dimming uses two DAC6578 DACs to generate a voltage in 0 V to 5 V
# 0 V -> full power; 5 V zero power
# Whether LED current is stable at low current depends on driver and LED
# Dimming in 100% to 10% is reliable, in 10% to 5%, can work but not always
# The DAC has 10 bit resolution, but the module that controls it
# takes values in 0 to 65535 as if it supported 32 bit
#
# In the code we use values in 0..1 to set the dimming, with both a master
# multiplier value and a per channel value such that:
# round(multiplier * value * 65535) is set in the DAC register

def print_chn_CC(chn):
    """Get CC dimming of one channel in [0..15]."""
    chn = round(chn)
    if chn < 0 | chn > 15 :
      print("Bad channel ", chn)
    elif chn < 8:
      print(f"dim[{chn}] = {(1 - dac1.channels[chn].value / 65535):.2f}")
    else:
      print(f"dim[{chn}] = {(1 - dac2.channels[chn - 8].value / 65535):.2f}")

def set_chn_CC(chn, value, multiplier = 1.0):
    """Set CC dimming of one channel [0..15] to value in [0..1]."""
    value = value * multiplier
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
    print_chn_CC(chn)

def set_all_CC(values, multiplier = 1.0):
    """Set the CC dimming of all 16 channels from a vector of values [0..1]."""
    if values.size == 1:
        values = numpy.tile(values, 16)
    elif values.size != 16:
        print("Channel values must have length 16")
    values = multiplier * values
    print(values)
    for chn in range(16):
        set_chn_CC(chn, values[chn])

## Voltage, current and power with INA228 sensor.

def print_raw_power():
    """Print the power, voltage and current reported by the INA228 sensor."""
    print(f"At drivers: {ina228.current:.3f} A, {ina228.bus_voltage:.2f} V, {ina228.power:.2f} W")

idle_power = ina228.power # overhead power use with all LEDs OFF
def print_LEDs_power():
    """Approximate joint power (W) used by all active LEDs."""
    print(f"LEDs power: {(ina228.power - idle_power):.2f} W")

def print_temperature():
    """Print the temperature (C) reported by the INA228 sensor."""
    print(f"Temperature: {ina228.die_temperature:.2f} °C")

## DS3231 RTC
## If no time value is available and battery has failed or missing time has to be set 
# we assume battery is keeping the RTC running so comment out this line
# ds3231.datetime = time.struct_time((2026, 11, 12, 1, 56, 0, 3, -1, -1))

## If the host has valid time from network or GPS the RTC can be set to it
def sync_RTC_localtime():
    """Synchronize the RTC to the host's local time."""
    ds3231.datetime = time.localtime()

def check_RTC_localtime():
    """Synchronize the RTC to the host's local time, if RTC has lost power."""
    if (ds3231.lost_power()):
        ds3231.datetime = time.localtime()

## print time or date
def print_RTC_time(head_text = ""):
    """Display current time as kept by the RTC."""
    t = ds3231.datetime
    print(f"{head_text}{t.tm_hour}:{t.tm_min:02}:{t.tm_sec:02}")

def print_RTC_date(head_text = ""):
    """Display current date as kept by the RTC."""
    t = ds3231.datetime
    print(f"{head_text}{days[int(t.tm_wday)]} {t.tm_year}-{t.tm_mon}-{t.tm_mday}")

def print_RTC_date_time(head_text = ""):
    """Display current date and time as kept by the RTC."""
    t = ds3231.datetime
    print(f"{head_text}{days[int(t.tm_wday)]} {t.tm_year}-{t.tm_mon}-{t.tm_mday} {head_text}{t.tm_hour}:{t.tm_min:02}:{t.tm_sec:02}")

def print_RTC_temperature():
    """Display the temperature of the RTC IC."""
    print(f"{ds3231.temperature} C")
