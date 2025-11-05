from common import *
import time
def req(var):
    device.write1(f'{var}?\n')
    print(f'{var}? -> {repr(device.readline1())}')

def wr(var, value):
    device.write1(f'{var} {value}\n')
    print(f'{var} = {value}')
    #device.readline1()
device.read_all()
device.read_all()
wait_time = 0.5

#req("PID:PID_P")


OUT_signal = 1.2

req("OUT:C")
time.sleep(wait_time)
wr("OUT:C",OUT_signal)

# req("OUT:B")
# time.sleep(wait_time)
# wr("OUT:B",OUT_signal)

time.sleep(wait_time)
# req("PID:I")
# time.sleep(wait_time)
# wr("PID:ENABLE",1)

# time.sleep(wait_time)
# req("PID:ENABLE")

# wait_time = 0.00
# req("PID:ENABLE")
# time.sleep(wait_time)
# wr("PID:ENABLE",0)
# time.sleep(wait_time)
# req("PID:ENABLE")
# time.sleep(wait_time)
# wr("PID:ENABLE",1)
# time.sleep(wait_time)
# req("PID:ENABLE")



# time.sleep(wait_time)
# for o in np.arange(0,OUT_signal,0.001):
#     wr("OUT:C",o)
#     time.sleep(0.01)
# wr("OUT:C",OUT_signal)
