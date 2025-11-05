import time
import serial
import numpy as np
# import matplotlib.pyplot as plt
import types


verbose = False

with open('serial.txt','r') as f:
    devno = f.readline().strip()
    #devno = "COM3"
device = serial.Serial(port=devno, baudrate=115200, stopbits=2,timeout=0.5)
#device = serial.Serial(port=devno, baudrate=921600/8, stopbits=2,timeout=0.5)



#Commands to automatically receive and send strings instead of bytestrings
def write1(self,data):
    global verbose
    if verbose:
        print(f"SERIAL.WRITE {repr(data)}")
    return self.write(data.encode('latin1'))
def read1(self,N):
    global verbose
    data = self.read(N).decode('latin1')
    if verbose:
        print(f"SERIAL.READ {repr(data)}")
    return data
def readline1(self):
    global verbose
    data = self.readline().decode('latin1')
    if verbose:
        print(f"SERIAL.READ {repr(data)}")
    return data

device.write1   = types.MethodType(write1, device)
device.read1    = types.MethodType(read1, device)
device.readline1= types.MethodType(readline1, device)

conv_periods = [15.5e-3,125e-3,250e-3,500e-3,1,4,8,16]
avg_periods  = [15.5e-3,125e-3,250e-3,500e-3]

def set_conv_avg(conv,avg):
    assert len(conv_periods)>conv>=0 and isinstance(conv,int)
    assert len(avg_periods)>avg>=0 and isinstance(avg,int)
    conv = conv&0b111
    avg  = avg & 0b11
    device.write1(f"T:CONFIG {(conv<<2)+(avg<<0)}\n")
    device.readline1()
    return np.max([conv_periods[conv] ,avg_periods[avg]])
