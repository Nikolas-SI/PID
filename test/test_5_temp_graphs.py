import matplotlib.pyplot as plt
from common import *

import sys
collect_duration = 30.
data = []
t0 = time.time()

set_conv_avg(0,1)

while time.time()-t0<collect_duration:
    device.write1("T:T0?\n")
    T0 = int(device.readline1())
    device.write1("T:T1?\n")
    T1 = int(device.readline1())
    t = time.time()
    data.append((t,T0,T1))
    sys.stdout.write(f'\rCollecting temperature data. {time.time()-t0:3.0f}s out of {collect_duration:.0f}')

data2 = np.array(data)
data2[:,1] = data2[:,1]/1e3
data2[:,2] = data2[:,2]/1e3
data2[:,0] = data2[:,0]- t0
data2[data2[:,1]<0,1] = np.nan
data2[data2[:,2]<0,2] = np.nan

fig = plt.Figure()
ax = fig.add_subplot(111,xlabel='Time (s)', ylabel='Temperature (deg C)')
ax.plot(data2[:,0],data2[:,1],label='T0')
ax.plot(data2[:,0],data2[:,2],label='T1')
ax.legend()
target = 'Temp log.png'
fig.savefig(target)
print(f'\nGraph saved to {target}')