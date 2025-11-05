import matplotlib.pyplot as plt
import matplotlib
matplotlib.use("TkAgg")
from gyro_dac_ctl import Gyro_dac_ctl
from collections import defaultdict
import time
import numpy as np
import sys
from PID_tracker import PID_tracker

save_fname = 'PID evaluation.csv'
skip_t = 0.5
data = np.loadtxt(save_fname,delimiter='\t',skiprows=1)
with open(save_fname,'r') as f:
    header = f.readline()[2:-1]
    header = header.split('\t')
ts = data[:,0]
data = data[ts>skip_t]
ts = data[:,0]

data2 = {}
polled_values = PID_tracker.poll_values
sim_values = {k: np.zeros_like(ts) for k in polled_values}
h_idx_map = {h:i for i,h in enumerate(header)}

for k in polled_values:
    sim_values[k][0] = data[0,h_idx_map[k]]
sel_idxs = [h_idx_map[k]  for k in 'P,I,D,Ierror_max,setpoint,value'.split(',')]
for i in range(1,len(ts)):
    in_row = data[i]
    P,I,D,Ierror_max,setpoint,value = in_row[sel_idxs]
    error = value - setpoint
    Ierror = sim_values['Ierror'][i-1]+error
    Ierror = np.clip(Ierror,-Ierror_max,Ierror_max)
    Derror = error - sim_values['error'][i-1]
    out = P*error + I*Ierror + D*Derror
    out = np.clip(out,0.,2.5)
    sim_values['value'][i] = value
    sim_values['error'][i] = error
    sim_values['Ierror'][i] = Ierror
    sim_values['output'][i] = out

fig,axs = plt.subplots(len(polled_values),1,sharex='col')
for i,key in enumerate(polled_values):
    v = data[:,h_idx_map[key]]
    simv = sim_values[key]
    ax = axs[i]
    ax.plot(ts, simv, '-', lw=5., alpha=0.4,color='g',label = f'SIM {key}')
    if key == 'value':
        ax.plot(ts, data[:,h_idx_map['setpoint']], 'r-', label=f'TSET')
    ax.autoscale(True)
    ylim = ax.get_ylim()
    ax.plot(ts,v,'k-',label=f'Eval {key}')
    ax.set_ylabel(key)
    ax.legend(loc='upper right')
    ax.set_ylim(ylim)
ax.set_xlabel('Time (s)')
fig.set_figheight(10.)
fig.set_figwidth(15.)
plt.show()
#Tests structure
