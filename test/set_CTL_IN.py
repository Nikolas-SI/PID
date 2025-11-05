import sys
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


OUT_signal = sys.argv[1]
req("OUT:C")
time.sleep(wait_time)
wr("OUT:C",OUT_signal)

time.sleep(wait_time)




# print("Your Username:", sys.argv[1])