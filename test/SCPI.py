__author__ = "Vladimir Soshenko"
import pyvisa as visa
import time
class SCPI_parameter(object):
    out_formatters = {
        str: '{0}'.format,
        float: '{0}'.format,
        int: '{0}'.format
    }
    def __init__(self,string,restrict_values=None,data_type=str,out_formatter = None, in_formatter = None,read_only=False,cached=True,units='',name_in_obj=None):
        self.units = units
        self.param_string = string
        self.restricted_values = restrict_values
        self.data_type = data_type
        self.out_formatter = self.out_formatters[self.data_type] if out_formatter is None else out_formatter
        self.in_formatter = data_type if in_formatter is None else in_formatter
        self.read_only = read_only
        self.cached = cached
        self.name = name_in_obj or string
    def __get__(self, obj, objtype=None):
        if obj is None:
            return self
        if not self.cached or self.param_string not in obj.param_cache:
            #print(self.param_string + '?')
            data = obj.dev.query((self.param_string + '?'))  # changes here
            if len(self.units) and data.endswith(self.units):
                data = data[:-len(self.units)]
            #print(data)
            data =self.in_formatter(data)
            obj.param_cache[self.name] = data
        else:
            data = obj.param_cache[self.name]
        return data
    def __set__(self, obj, val):
        if self.read_only:
            raise Exception('Error when trying to write to {0} that is read only'.format(self.param_string))
        if not isinstance(val,self.data_type):
            val = self.data_type(val)
        if self.restricted_values and val not in self.restricted_values:
            raise Exception('Try to write {0} that have restricted value range {1} with value {2}'.format(self.param_string,self.restricted_values,val))
        #print(self.param_string+' '+self.out_formatter(val)+self.units)
        obj.dev.write(self.param_string+' '+self.out_formatter(val)+self.units)
        obj.param_cache[self.name] = val  # changes here
        time.sleep(0.01)
        # try:
        #     obj.dev.query('') #Temporary
        # except:
        #     pass
    def __set_name__(self, owner, name):
        self.name = name