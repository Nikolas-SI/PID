from serial.tools import list_ports
'''Выводит доступные COM порты'''
ports = [p.device for p in list_ports.comports()]
print("Доступные порты:", ports)