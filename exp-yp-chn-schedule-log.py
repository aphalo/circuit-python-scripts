# Automated channel dimming for the cucumber experiment
# 2026-12-04
import led_drv_16ch
import numpy
import time
import sys

# set up logging to file

class Tee:
    def __init__(self, *streams):
        self.streams = streams

    def write(self, data):
        for s in self.streams:
            s.write(data)
            s.flush()

    def flush(self):
        for s in self.streams:
            s.flush()

# everything displayed on at the Python prompt is logged to a file
# all log output from this script are appended to the same text file!
log_file = open("chn-schedule.log", "a", encoding="utf-8")
sys.stdout = Tee(sys.__stdout__, log_file)

### Setup dimming
# dimming values for equal PFD per channel based on spectral measurements
# on 2026-12-04 25 umol m-2 s-1 for each of 11 channels, total 275 umol m-2 s-1
dim_balanced = numpy.array([0, 0, 0, 0,
                            0.57, 0.59, 0.36, 0.35,
                            0.46, 1.00, 0.00, 0.60,
                            0.39, 0.25, 0.29, 0.49])
dim_multiplier = 1/3 # value between 1 and 1/3

### Sequence settings
step_delay = 60 * 5 # time per step in seconds
chn_seq = numpy.array([4,5,6,7,8,9,11,12,13,14,15]) # channels
rng = numpy.random.default_rng()
# rng = numpy.random.default_rng(seed=42) use seed for reproducible order

### RTC
led_drv_16ch.check_RTC_localtime()
led_drv_16ch.print_RTC_date_time()

## Setup dimming balanced for Q total and equal Q per channel
led_drv_16ch.set_all_off()
led_drv_16ch.set_all_CC(dim_balanced, multiplier=dim_multiplier)
led_drv_16ch.print_LEDs_power() # should be near zero

## start with all ON
led_drv_16ch.print_RTC_date_time((head_text = "Start: ")
led_drv_16ch.set_all_on()
led_drv_16ch.print_RTC_time(head_text = "All channels ON at ")
led_drv_16ch.print_LEDs_power()
time.sleep(step_delay * 1.5)
for chn in rng.shuffle(chn_seq):
    for multiplier in numpy.array([0, 1, 2]):
        led_drv_16ch.set_chn_CC(value = dim_balanced[chn],
                                multiplier = multiplier * dim_multiplier)
        led_drv_16ch.print_RTC_time(head_text = f"Channel {chn} dimmed to {multiplier} at ")
        led_drv_16ch.print_LEDs_power()
        time.sleep(step_delay)    
## Switch all OFF
led_drv_16ch.set_all_off()
led_drv_16ch.print_RTC_time(head_text = "All channels OFF at ")
led_drv_16ch.print_LEDs_power()
time.sleep(step_delay * 1.5)    
led_drv_16ch.print_RTC_date_time(head_text = "End: ")

## Important close log file

log_file.close()
