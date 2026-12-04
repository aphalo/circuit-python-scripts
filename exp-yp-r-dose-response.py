import led_drv_16ch
import numpy

### Setup treatments
# balanced dimming across channels
dim_balanced = numpy.array([0, 0, 0, 0,
                            0.54, 0.56, 0.36, 0.31,
                            0.40, 0.70, 0.40, 0.53,
                            0.6, 0.25, 0.27, 0.44])

### Master dimming setting
master_dim_ctrl = 1/3

# START HERE EACH ROUND!!
### set background as in previous experimenst
#############
## Setup dimming balanced for Q total approx PAR 155 to 200 umol m-2 s-1 
led_drv_16ch.set_all_off()
led_drv_16ch.set_all_CC(master_dim_ctrl, dim_balanced)
led_drv_16ch.print_LEDs_power() # should be near zero

## Control base condition
led_drv_16ch.set_all_on()
led_drv_16ch.print_LEDs_power()
## Switch all off
# led_drv_16ch.set_all_off()

## No 660 nm 0%
led_drv_16ch.set_chn_CC(13, 0.0)
led_drv_16ch.print_LEDs_power()
## Switch all off
# led_drv_16ch.set_all_off()

# set 660nm at 10%
led_drv_16ch.set_chn_CC(13, 0.10)
led_drv_16ch.print_LEDs_power()
# led_drv_16ch.set_all_off()

# set 660nm at 15%
# led_drv_16ch.set_all_on()
led_drv_16ch.set_chn_CC(13, 0.15)
led_drv_16ch.print_LEDs_power()
# led_drv_16ch.set_all_off()

# set 660nm at 0%
# led_drv_16ch.set_all_on()
led_drv_16ch.set_chn_CC(13, 0.00)
led_drv_16ch.print_LEDs_power()
# led_drv_16ch.set_all_off()

## DARK RESPIRATION!!!
## Switch all off
led_drv_16ch.set_all_off()

