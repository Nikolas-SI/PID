from common import *
import time
offset = 0.
amplitude = 2.5
period = 2.
pause = 0.02
Nperiods = 10
signal_increment = amplitude*pause/period
data = np.arange(int(Nperiods*period/pause))
data = offset + ((data*signal_increment)%amplitude)

for ch in 'ABCDEF':
    input(f'Sawtooth signal on channel {ch}. Press ENTER when ready')
    for x in data:
        device.write1(f'OUT:{ch} {x:.5f}\n')
        #device.readline1()
        time.sleep(pause)
