from SCPI import *
from serial import Serial
import time
import numpy as np

import pyvisa as visa
from pyvisa import constants

rm = visa.ResourceManager()

class Gyro_dac_ctl:
    open_resource_kwargs = dict(read_termination='\n',write_termination='\n')
    out_A = SCPI_parameter("OUT:A",read_only=False,data_type=float,out_formatter='{:.5f}'.format)
    out_B = SCPI_parameter("OUT:B",read_only=False,data_type=float,out_formatter='{:.5f}'.format)
    out_C = SCPI_parameter("OUT:C",read_only=False,data_type=float,out_formatter='{:.5f}'.format)
    out_D = SCPI_parameter("OUT:D",read_only=False,data_type=float,out_formatter='{:.5f}'.format)
    out_E = SCPI_parameter("OUT:E",read_only=False,data_type=float,out_formatter='{:.5f}'.format)
    out_F = SCPI_parameter("OUT:F",read_only=False,data_type=float,out_formatter='{:.5f}'.format)
    out_A_fast = SCPI_parameter("A",read_only=False,data_type=int, out_formatter='{:04X}'.format)
    out_B_fast = SCPI_parameter("B",read_only=False,data_type=int, out_formatter='{:04X}'.format)
    out_C_fast = SCPI_parameter("C",read_only=False,data_type=int, out_formatter='{:04X}'.format)
    out_D_fast = SCPI_parameter("D",read_only=False,data_type=int, out_formatter='{:04X}'.format)
    out_E_fast = SCPI_parameter("E",read_only=False,data_type=int, out_formatter='{:04X}'.format)
    out_F_fast = SCPI_parameter("F",read_only=False,data_type=int, out_formatter='{:04X}'.format)
    T_config = SCPI_parameter("T:CONFIG",read_only=False,data_type=int)
    T0 = SCPI_parameter("T:T0",read_only=True,data_type=int)
    T1 = SCPI_parameter("T:T1",read_only=True,data_type=int)
    T2 = SCPI_parameter("T:T2",read_only=True,data_type=int)
    T3 = SCPI_parameter("T:T3",read_only=True,data_type=int)
    PID_enable = SCPI_parameter("PID:ENABLE",read_only=False,data_type=int)

    PID_P = SCPI_parameter("PID:P",read_only=False,data_type=float,cached=True)
    PID_I = SCPI_parameter("PID:I",read_only=False,data_type=float,cached=True)
    PID_D = SCPI_parameter("PID:D", read_only=False, data_type=float, cached=True)
    PID_Tset = SCPI_parameter("PID:TSET", read_only=False, data_type=int, cached=False)
    PID_Ierror_max = SCPI_parameter("PID:IERROR_MAX",read_only=False,data_type=int,cached=True)
    PID_error = SCPI_parameter("PID:ERROR",read_only=True,data_type=float)
    PID_Ierror = SCPI_parameter("PID:IERROR",read_only=False,data_type=float)
    PID_E2 = SCPI_parameter("PID:E2",read_only=True,data_type=float)
    PID_E2_filter = SCPI_parameter("PID:E2_FILTER",read_only=False,data_type=float)
    MEM_PID_enable = SCPI_parameter("MEM:PID:ENABLE",read_only=False,data_type=int)
    MEM_PID_P = SCPI_parameter("MEM:PID:P", read_only=False, data_type=float)
    MEM_PID_I = SCPI_parameter("MEM:PID:I", read_only=False, data_type=float)
    MEM_PID_D = SCPI_parameter("MEM:PID:D", read_only=False, data_type=float)
    MEM_PID_Ierror_max = SCPI_parameter("MEM:PID:IERROR_MAX", read_only=False, data_type=int)
    MEM_PID_Tset = SCPI_parameter("MEM:PID:TSET", read_only=False, data_type=int)
    MEM_T_config = SCPI_parameter("MEM:T:CONFIG",read_only=False,data_type=int)
    MEM_PID_E2_filter = SCPI_parameter("MEM:PID:E2_FILTER",read_only=False,data_type=float)
    MEM_out_A = SCPI_parameter("MEM:OUT:A",read_only=False,data_type=float)
    MEM_out_B = SCPI_parameter("MEM:OUT:B",read_only=False,data_type=float)
    MEM_out_C = SCPI_parameter("MEM:OUT:C",read_only=False,data_type=float)
    MEM_out_D = SCPI_parameter("MEM:OUT:D",read_only=False,data_type=float)
    MEM_out_E = SCPI_parameter("MEM:OUT:E",read_only=False,data_type=float)
    MEM_out_F = SCPI_parameter("MEM:OUT:F",read_only=False,data_type=float)
    SAVE      = SCPI_parameter("MEM:SAVE",read_only=False,data_type=int,restrict_values=(1,))
    RESTORE   = SCPI_parameter("MEM:RESTORE", read_only=False, data_type=int, restrict_values=(1,))

    def __init__(self,host=None, port=None,serial_no=None,baud_rate=921600//8):
        # priority to IP connection
        self.param_cache = dict()
        self.rm = visa.ResourceManager()
        kwargs = self.open_resource_kwargs.copy()
        if serial_no is not None:
            resource = f'ASRL{serial_no}::INSTR'
            kwargs['baud_rate']=baud_rate
            kwargs['stop_bits'] = constants.StopBits.two
            #open_resource_kwargs['flow_control'] = visa.
        elif host is not None:
            if port is not None:
                resource = 'TCPIP0::' + host + '::' + str(port) + '::SOCKET'
            else:
                resource = 'TCPIP0::' + host + '::inst0::INSTR'
        else:
            raise Exception('No VISA resource specified')
        print(resource)
        self.dev = self.rm.open_resource(resource, **kwargs)

        self.dev.timeout = 1000
    def save_values(self):
        fields = ['MEM_PID_enable','MEM_PID_P','MEM_PID_I','MEM_PID_D','MEM_PID_Ierror_max',\
        'MEM_PID_Tset','MEM_T_config','MEM_PID_E2_filter','MEM_out_A','MEM_out_B',\
        'MEM_out_C','MEM_out_D','MEM_out_E','MEM_out_F']
        for f in fields:
            val = getattr(self, f[4:])
            setattr(self,f,val)
        self.SAVE = 1
    def __del__(self):
        self.dev.close()