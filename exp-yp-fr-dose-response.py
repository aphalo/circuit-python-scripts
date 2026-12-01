import led_drv_16ch
import numpy

### Setup treatments
# balanced dimming across channels
dim_balanced = numpy.array([0, 0, 0, 0,
                            0.54, 0.56, 0.36, 0.31,
                            0.40, 0.70, 0.40, 0.53,
                            0.6, 0.25, 0.27, 0.44])

### Channel sets for treatments (bits 15 -> 0)
chn_treaA = 0b0001_0000_0000_1111 # no FR

### Master dimming setting
master_dim_ctrl = 1/3

# START HERE EACH ROUND!!
### set background as in previous experimenst
#############
## Setup dimming balanced for Q total approx PAR 155 to 200 umol m-2 s-1 
led_drv_16ch.set_all_off()
led_drv_16ch.set_all_CC(master_dim_ctrl, dim_balanced)
led_drv_16ch.print_LEDs_power() # should be near zero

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

# set far red at 10%
led_drv_16ch.set_chn_CC(12, 0.1)
led_drv_16ch.set_all_on()
led_drv_16ch.print_LEDs_power()
# led_drv_16ch.set_all_off()

# set far red at 20%
# led_drv_16ch.set_all_on()
led_drv_16ch.set_chn_CC(12, 0.2)
led_drv_16ch.print_LEDs_power()
# led_drv_16ch.set_all_off()

# set far red at 40%
# led_drv_16ch.set_all_on()
led_drv_16ch.set_chn_CC(12, 0.4)
led_drv_16ch.print_LEDs_power()
# led_drv_16ch.set_all_off()

# set far red at 60%
# led_drv_16ch.set_all_on()
led_drv_16ch.set_chn_CC(12, 0.6)
led_drv_16ch.print_LEDs_power()
# led_drv_16ch.set_all_off()

# set far red at 80%
# led_drv_16ch.set_all_on()
led_drv_16ch.set_chn_CC(12, 0.8)
led_drv_16ch.print_LEDs_power()
# led_drv_16ch.set_all_off()

# set far red at 100%
# led_drv_16ch.set_all_on()

led_drv_16ch.set_chn_CC(12, 1.0)
led_drv_16ch.print_LEDs_power()
# led_drv_16ch.set_all_off()

# set far red at 0%
# led_drv_16ch.set_all_on()
led_drv_16ch.set_chn_CC(12, 0.0)
led_drv_16ch.print_LEDs_power()
# led_drv_16ch.set_all_off()

## Pure FR
led_drv_16ch.set_chn_CC(12, 1.0)
led_drv_16ch.set_all_off()
led_drv_16ch.set_chn_on(12)
led_drv_16ch.print_LEDs_power()
## Switch all off
# led_drv_16ch.set_all_off()

## DARK RESPIRATION!!!
## Switch all off
led_drv_16ch.set_all_off()

