import led_drv_16ch
import numpy

### Setup treatments
### Master dimming setting
master_dim_PSctrl = 1/2
master_dim_PS1 = 1
master_dim_PS2 = 1

# balanced dimming across channels
dim_balanced = numpy.array([0, 0, 0, 0,
                            0, 0, 0.35, 0.3,
                            0.5, 1.0, 0, 0.42,
                            0.5, 0, 0.27, 0])
# balanced dimming across channels, chn 12, FR * 2
dim_balanced_PSctrl = numpy.array([0, 0, 0, 0,
                            0, 0, 0.35, 0.3,
                            0.5, 1.0, 0, 0.42,
                            1.0, 0, 0.27, 0]) 

### Channel sets for treatments (bits 15 -> 0)
chn_PS1 = 0b1011_1101_0111_1111 # high PQ redox state
chn_PS1FR = 0b1010_1101_0111_1111 # high PQ redox state + FR
chn_PS2 = 0b1111_0110_1011_1111 # low PQ redox state
chn_PS2FR = 0b1110_0110_1011_1111 # low PQ redox state + FR
chn_PSctrl = 0b1011_0100_0011_1111 # medium PQ redox state
chn_PSctrlFR = 0b1010_0100_0011_1111 # medium PQ redox state + FR

### RTC
led_drv_16ch.print_RTC_date()led_drv_16ch.print_RTC_time()
led_drv_16ch.print_RTC_temperature()

#############
## Setup dimming balanced for Q total
led_drv_16ch.set_all_off()
led_drv_16ch.print_LEDs_power() # should be near zero

###
# START HERE A NEW ROUND!

## PS control
led_drv_16ch.set_all_CC(dim_balanced_PSctrl, master_dim_PSctrl)
led_drv_16ch.set_all_state(chn_PSctrl)
led_drv_16ch.print_LEDs_power()
## Switch all off
# led_drv_16ch.set_all_off()

## Switch all off
led_drv_16ch.set_all_off()
## PS2
led_drv_16ch.set_all_CC(dim_balanced, master_dim_PS2)
led_drv_16ch.set_all_state(chn_PS2)
led_drv_16ch.print_LEDs_power()

## PS2 + FR
led_drv_16ch.set_all_state(chn_PS2FR)
led_drv_16ch.print_LEDs_power()

## PS2 + FR * 2
led_drv_16ch.set_chn_CC(12, 1.0)
led_drv_16ch.print_LEDs_power()

## PS2 + FR * 0
led_drv_16ch.set_chn_CC(12, 0.0)
led_drv_16ch.print_LEDs_power()

## Switch all off
led_drv_16ch.set_all_off()
## PS1
led_drv_16ch.set_all_state(chn_PS1)
led_drv_16ch.set_all_CC(dim_balanced, master_dim_PS1)
led_drv_16ch.print_LEDs_power()
## Switch all off
# led_drv_16ch.set_all_off()

## PS1 + FR
led_drv_16ch.set_all_state(chn_PS1FR)
led_drv_16ch.print_LEDs_power()

## PS1 + FR * 2
led_drv_16ch.set_chn_CC(12, 1.0)
led_drv_16ch.print_LEDs_power()

## PS1 + FR * 0
led_drv_16ch.set_chn_CC(12, 0.0)
led_drv_16ch.print_LEDs_power()

## Switch all off
led_drv_16ch.set_all_off()
## PS control
led_drv_16ch.set_all_CC(dim_balanced_PSctrl, master_dim_PSctrl)
led_drv_16ch.set_all_state(chn_PSctrl)
led_drv_16ch.print_LEDs_power()
## Switch all off
# led_drv_16ch.set_all_off()

## PS control + FR
led_drv_16ch.set_all_state(chn_PSctrlFR)
led_drv_16ch.print_LEDs_power()

## PS control + FR * 2
led_drv_16ch.set_chn_CC(12, 1.0)
led_drv_16ch.print_LEDs_power()

## PS control + FR * 0
led_drv_16ch.set_chn_CC(12, 0.0)
led_drv_16ch.print_LEDs_power()

## DARK RESPIRATION!!!
## Switch all off
led_drv_16ch.set_all_off()

### RTC
led_drv_16ch.print_RTC_date()
led_drv_16ch.print_RTC_time()
led_drv_16ch.print_RTC_temperature()
