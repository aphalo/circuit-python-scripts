import led_drv_16ch
import numpy

### Setup treatments
# balanced dimming across channels
dim_balanced = numpy.array([0, 0, 0, 0,
                            0.57, 0.59, 0.36, 0.35,
                            0.46, 1.00, 0.00, 0.60,
                            0.39, 0.25, 0.29, 0.49])

### Master dimming setting
master_dim_ctrl = 1/3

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

led_drv_16ch.set_all_state(one_off[11])
led_drv_16ch.print_LEDs_power()
## Switch all off
led_drv_16ch.set_all_off()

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

## DARK RESPIRATION!!!
## Switch all off
led_drv_16ch.set_all_off()

### RTC
led_drv_16ch.print_RTC_date()
led_drv_16ch.print_RTC_time()
led_drv_16ch.print_RTC_temperature()




## No Red
led_drv_16ch.set_all_state(chn_treaE)
led_drv_16ch.print_LEDs_power()
## Switch all off
led_drv_16ch.set_all_off()


