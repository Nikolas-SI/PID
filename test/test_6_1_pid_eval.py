import matplotlib

from PID_tracker import PID_tracker

matplotlib.use("TkAgg")
from gyro_dac_ctl import Gyro_dac_ctl
import numpy as np
import sys

sampling_time = 0.008
save_fname = 'PID evaluation.csv'

with open('serial.txt', 'r') as f:
    #devno = f.readline().strip()
    devno = "COM4"
scpi_device = Gyro_dac_ctl(serial_no=int(devno[3:]))

scpi_device.T_config = 0
v0 = scpi_device.T0
scpi_device.PID_Ierror = 0

p = PID_tracker(scpi_device)
p.sleep(0.01)
scpi_device.PID_enable = 1

p.update(P=0, I=0, D=0, Ierror_max=0., setpoint=v0)
Ihigh = 10000000
Pval = 1.5/(Ihigh*p.dt)
v_hi = v0 + int(Ihigh * p.dt)
v_lo  = v0 - int(Ihigh * p.dt)

sim_entries = [
    (.25, dict(setpoint=v_hi)),
    (.25, dict(setpoint=v_lo)),
    (.25, dict(setpoint=v_hi, P=-Pval*.2)),
    (.25, dict(setpoint=v_lo)),
    (.25, dict(setpoint=v_hi, P=+Pval*.2)),
    (.25, dict(setpoint=v_lo)),
    (.25, dict(setpoint=v_hi, P=-Pval)),
    (.25, dict(setpoint=v_lo)),
    (.25, dict(setpoint=v_hi, P=+Pval)),
    (.25, dict(setpoint=v_lo)),
    (2., dict(Ierror_max=Ihigh)),
    (2., dict(setpoint=v_lo)),
    (1., dict(setpoint=v_hi)),
    (4., dict(setpoint=v_lo, I=-0.0001)),
    (4., dict(setpoint=v_hi)),
]
total_eval_time = sum(x[0] for x in sim_entries)
evaled_time = 0.
p.dev.PID_enable = 1
for delay, new_vals in sim_entries:
    p.update(**new_vals)
    p.sleep(delay)
    evaled_time += delay
    sys.stdout.write(f'\rRunning PID evaluation {evaled_time}/{total_eval_time} s      ')
print('')
p.dev.PID_enable = 0
# resample data
p.save_to_csv(save_fname)
