import led_drv_16ch
import numpy

### Setup treatments
# balanced dimming across channels
dim_balanced = numpy.array([0, 0, 0, 0,
                            0.54, 0.56, 0.36, 0.31,
                            0.40, 0.70, 0.40, 0.53,
                            0.6, 0.25, 0.27, 0.44])

### Channel sets for treatments (bits 15 -> 0)
chn_ctrl  = 0b0000_0000_0000_1111 # all ON
chn_treaA = 0b0001_0000_0000_1111 # no FR
chn_treaB = 0b0000_0000_0011_1111 # no UVA
chn_treaC = 0b0000_0000_1100_1111 # no blue
chn_treaD = 0b0000_0111_0000_1111 # no green
chn_treaE = 0b1110_1000_0000_1111 # no red

chn_treaF = 0b1000_1000_0000_1111 # no short red
chn_treaG = 0b0110_0000_0000_1111 # no long red

### Master dimming setting
master_dim_ctrl = 1/3
master_dim_treaA = 1/3
master_dim_treaB = 1/3
master_dim_treaC = 1/3
master_dim_treaD = 1/3

#############
## Setup dimming balanced for Q total
led_drv_16ch.set_all_off()
led_drv_16ch.set_all_CC(dim_balanced, master_dim_ctrl)
led_drv_16ch.print_LEDs_power() # should be near zero

### RTC
# led_drv_16ch.print_RTC_date_time()
# led_drv_16ch.print_RTC_temperature()

## Control
led_drv_16ch.set_all_on()
led_drv_16ch.print_LEDs_power()
## Switch all off
# led_drv_16ch.set_all_off()

## No Blue
led_drv_16ch.set_all_state(chn_treaC)
led_drv_16ch.print_LEDs_power()
## Switch all off
# led_drv_16ch.set_all_off()

## Control
led_drv_16ch.set_all_on()
led_drv_16ch.print_LEDs_power()
## Switch all off
# led_drv_16ch.set_all_off()

## No short Red
led_drv_16ch.set_all_state(chn_treaF)
led_drv_16ch.print_LEDs_power()
## Switch all off
# led_drv_16ch.set_all_off()

## Control
led_drv_16ch.set_all_on()
led_drv_16ch.print_LEDs_power()
## Switch all off
# led_drv_16ch.set_all_off()

## No long Red
led_drv_16ch.set_all_state(chn_treaG)
led_drv_16ch.print_LEDs_power()
## Switch all off
# led_drv_16ch.set_all_off()

## Control
led_drv_16ch.set_all_on()
led_drv_16ch.print_LEDs_power()
## Switch all off
# led_drv_16ch.set_all_off()

## No FR
led_drv_16ch.set_all_state(chn_treaA)
led_drv_16ch.print_LEDs_power()
## Switch all off
# led_drv_16ch.set_all_off()

## Control
led_drv_16ch.set_all_on()
led_drv_16ch.print_LEDs_power()
## Switch all off
# led_drv_16ch.set_all_off()

## No UV
led_drv_16ch.set_all_state(chn_treaB)
led_drv_16ch.print_LEDs_power()
## Switch all off
#led_drv_16ch.set_all_off()

## Control
led_drv_16ch.set_all_on()
led_drv_16ch.print_LEDs_power()
## Switch all off
# led_drv_16ch.set_all_off()

## No Green
led_drv_16ch.set_all_state(chn_treaD)
led_drv_16ch.print_LEDs_power()
## Switch all off
# led_drv_16ch.set_all_off()

## Control
led_drv_16ch.set_all_on()
led_drv_16ch.print_LEDs_power()
## Switch all off
# led_drv_16ch.set_all_off()

## DARK RESPIRATION!!!
## Switch all off
led_drv_16ch.set_all_off()
led_drv_16ch.print_LEDs_power()


### RTC
led_drv_16ch.print_RTC_date()
led_drv_16ch.print_RTC_time()
led_drv_16ch.print_RTC_temperature()

## No Red
# led_drv_16ch.set_all_state(chn_treaE)
# led_drv_16ch.print_LEDs_power()
## Switch all off
# led_drv_16ch.set_all_off()

## Control
# led_drv_16ch.set_all_on()
# led_drv_16ch.print_LEDs_power()
## Switch all off
# led_drv_16ch.set_all_off()

