import time
from collections import defaultdict

import numpy as np

from gyro_dac_ctl import Gyro_dac_ctl


class tracking_value():
    def __init__(self, name, step_like=False, write_callback=None):
        self.name = name
        self.step_like = step_like
        self.write_callback = write_callback

    def get_vals(self, instance):
        return instance.tracking_history[self.name]

    def __get__(self, instance, owner):
        vals = self.get_vals(instance)
        if len(vals):
            return vals[-1][1]
        else:
            return None

    def __set__(self, instance, value):
        t = instance.current_time()
        vals = self.get_vals(instance)
        if self.write_callback is not None:
            self.write_callback(instance, self.name, value)
        if self.step_like and len(vals):
            vals.append((t, self.__get__(instance, None)))
        vals.append((t, value))


class interpolating_value():
    """
        depends on instance.dt, instance.tracking_history
    """

    def __init__(self, name, round_time=True):
        self.name = name
        self.round_time = round_time

    def get_vals(self, instance):
        return instance.tracking_history[self.name]

    def __get__(self, instance, owner):
        vals = self.get_vals(instance)
        if len(vals):
            return vals[-1][1]
        else:
            return None

    def __set__(self, instance, value):
        t = instance.current_time()
        dt = instance.dt
        vals = self.get_vals(instance)
        if len(vals) == 0:
            vals.append([t, value])
            return
        last_t = vals[-1][0]
        if t - last_t < dt:
            vals[-1][1] = value
            return
        Npoints = int(np.round((t - last_t) / dt))
        last_value = vals[-1][1]
        dvalue = (value - last_value) / (Npoints)
        for i in range(1, Npoints + 1):
            vals.append((last_t + i * dt, last_value + i * dvalue))
        # assert vals[-1][1] == value


class PID_tracker(object):
    device_vars_mappings = dict(P="PID_P",
                                I="PID_I",
                                D="PID_D",
                                Ierror_max="PID_Ierror_max",
                                setpoint="PID_Tset",
                                output="out_A",
                                value="T0",
                                error="PID_error",
                                Ierror="PID_Ierror")
    poll_values = ["output", "value", "error", "Ierror"]

    def dev_callback(self, name, value):
        dname = self.device_vars_mappings[name]
        setattr(self.dev, dname, value)

    P = tracking_value("P", step_like=True, write_callback=dev_callback)
    I = tracking_value("I", step_like=True, write_callback=dev_callback)
    D = tracking_value("D", step_like=True, write_callback=dev_callback)
    Ierror_max = tracking_value("Ierror_max", step_like=True, write_callback=dev_callback)
    setpoint = tracking_value("setpoint", step_like=True, write_callback=dev_callback)
    output = interpolating_value("output")
    Ierror = interpolating_value("Ierror")
    error = interpolating_value("error")
    value = interpolating_value("value")

    def __init__(self, device, dt=0.008):
        assert isinstance(device, Gyro_dac_ctl)
        self.dev = device
        self.time0 = time.time()
        self.ts = []
        self.tracking_history = defaultdict(list)
        self.dt = dt
        self.setpoint = 0.
        self.value = 0.
        self.P = 0.
        self.I = 0.
        self.D = 0.

    def current_time(self):
        return time.time() - self.time0

    def step_time(self, new_value):
        time = self.current_time()

    def get_history(self, name):
        h = self.tracking_history[name]
        if len(h) == 0:
            return [], []
        h = np.array(h)
        return h[:, 0], h[:, 1]

    def sleep(self, sleep_time):
        t0 = time.time()
        while time.time() - t0 < sleep_time:
            for vname in self.poll_values:
                dev_name = self.device_vars_mappings[vname]
                setattr(self, vname, getattr(self.dev, dev_name))

    def update(self, **kwargs):
        for k, v in kwargs.items():
            setattr(self, k, v)

    def save_to_csv(self, save_fname):
        t_resample, v = self.get_history('value')
        field_names = list(self.device_vars_mappings.keys())
        newvs = []
        for i, key in enumerate(field_names):
            t, v = self.get_history(key)
            newv = np.interp(t_resample, t, v, )
            newvs.append(newv)
        newvs = [t_resample] + newvs
        field_names = ['time'] + field_names
        np.savetxt(save_fname, np.array(newvs).T, header='\t'.join(field_names), delimiter='\t')
        print(f'Evaluation data saved to {save_fname}')
