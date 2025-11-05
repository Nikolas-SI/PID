from gyro_dac_ctl import Gyro_dac_ctl
from PySide6 import QtCore,QtGui,QtWidgets
from PySide6.QtWidgets import QLabel,QWidget,QLineEdit,QDoubleSpinBox,QCheckBox,\
    QMainWindow,QApplication,QHBoxLayout,QVBoxLayout,QFormLayout
import sys
import matplotlib
matplotlib.use('Qt5Agg')
#matplotlib.rcParams['backend.qt5']='PySide2'
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure
from matplotlib.lines import Line2D
import numpy as np
import time

Tsample = 8.e-3

class Plot(FigureCanvas):
    def __init__(self,parent=None,labels=('',''),points_limit=1000,width=10.,height=5.):
        self.fig = Figure(figsize=[width,height])
        self.fig.subplots_adjust(left=0.15,bottom=0.22,right=0.98,top=0.98)
        self.axes = self.fig.add_subplot(111)
        self.axes.set_xlabel(labels[0])
        self.axes.set_ylabel(labels[1])
        self.axes.set_autoscale_on(True)
        self.points_limit = points_limit
        FigureCanvas.__init__(self, self.fig)
        FigureCanvas.setSizePolicy(self,
                                   QtWidgets.QSizePolicy.Expanding,
                                   QtWidgets.QSizePolicy.Expanding)
        FigureCanvas.updateGeometry(self)
        self.lines = {}
        self.setParent(parent)
        #self.fig.hold(True)
        self.drawRequested = False
        self.image = None
    def setPointFormat(self,pf):
        self.pointFormat = pf
    def addPoint(self,x,y,lineLabel,plotParams={'marker':'+'}.copy()):
        l = self.lines.get(lineLabel,None)
        if l:
            xdata = np.append(l.get_xdata(),x)
            ydata = np.append(l.get_ydata(),y)
            if len(xdata)>self.points_limit:
                xdata, ydata = xdata[1:], ydata[1:]
            l.set_data(xdata,ydata)
        else:
            if 'label' not in plotParams:
                plotParams['label'] = lineLabel
            l = Line2D(np.array([x]),np.array([y]),**plotParams)
            self.axes.add_line(l)
            self.lines[lineLabel] = l
            self.axes.legend(loc='lower left')
        self.axes.relim()
        self.axes.autoscale_view()
        self.requestDraw()
    def requestDraw(self):
        if self.isVisible():
            self.draw()
            self.drawRequested = False
        else:
            self.drawRequested = True
    def showEvent(self, *args, **kwargs):
        super(Plot,self).showEvent(*args, **kwargs)
        if self.drawRequested:
            self.draw()
    @QtCore.Slot()
    def clearPlot(self,label):
        l = self.lines.get(label,None)
        if l:
            l.remove()
            del self.lines[label]
        self.axes.legend()
        self.requestDraw()
    @QtCore.Slot()
    def clear(self):
        self.lines.clear()
        self.axes.clear()
        self.axes.legend()
        self.image = None
        self.requestDraw()
    @QtCore.Slot()
    def imshow(self,data):
        if self.image is None:
            self.image = self.axes.imshow(data,interpolation='nearest')
        self.requestDraw()

class PIDControl_ui(QtCore.QObject):
    def __init__(self,mw):
        assert isinstance(mw,QMainWindow)
        QtCore.QObject.__init__(self,mw)
        widget = QWidget(mw)
        mw.setCentralWidget(widget)
        main_layout = QHBoxLayout(widget)
        plot_layout = QVBoxLayout()
        params_layout = QFormLayout()
        main_layout.addLayout(plot_layout)
        main_layout.addLayout(params_layout)

        self.temp_graph  = Plot(mw,labels=('times (s)','T (deg C)'))
        self.out_graph = Plot(mw,labels=('times (s)','OUT (V)'))
        self.error_graph = Plot(mw, labels=('times (s)', 'std(error) deg C'))
        plot_layout.addWidget(self.temp_graph)
        plot_layout.addWidget(self.error_graph)
        plot_layout.addWidget(self.out_graph)
        def addFloatInputToLayout(label,minValue,maxValue,step=0.01,decimals=12):
            widget = QDoubleSpinBox(mw)
            widget.setSingleStep(step)
            widget.setDecimals(decimals)
            widget.setMinimum(minValue)
            widget.setMaximum(maxValue)
            widget.setValue((minValue+maxValue)/2.)
            params_layout.addRow(label,widget)
            return widget
        self.PID_enable = QCheckBox(mw)
        params_layout.addRow('Enabled', self.PID_enable)
        self.P = addFloatInputToLayout("P",-1000.,1000.)
        self.I = addFloatInputToLayout("I",-1000.,1000.)
        self.D = addFloatInputToLayout("D", -1000., 1000.)
        self.Tset = addFloatInputToLayout("T setpoint", -30., 50.,step=0.5)
        self.Ierror_max = addFloatInputToLayout("Int error limit ", 0., 1e8,10)
        self.E2filter   = addFloatInputToLayout("E2 filter", 0., 1.,step=0.0001,)
        self.Tconfig = addFloatInputToLayout("Tconfig", 0., 32., step=1., )


        self.Kp = addFloatInputToLayout("Kp V/deg",0.,10.,decimals=3)
        self.T_I = addFloatInputToLayout("Integration time, s", 0.01, 100.,decimals =2)
        self.maxI_out = addFloatInputToLayout("MAX I out, V",0.,2.5,decimals=3)
        self.negative_feedback = QCheckBox(mw)
        params_layout.addRow("Negative feedback", self.negative_feedback)
        self.clear_plots = QtWidgets.QPushButton(mw)
        self.clear_plots.setText('Clear plots')
        params_layout.addRow('',self.clear_plots)
        self.reset_Ierror = QtWidgets.QPushButton(mw)
        self.reset_Ierror.setText('Reset Integrator')
        params_layout.addRow(self.reset_Ierror)

        self.save = QtWidgets.QPushButton(mw)
        self.save.setText('Save to FLASH')
        params_layout.addRow(self.save)

def_colors = ['#1f77b4', '#ff7f0e', '#2ca02c', '#d62728', '#9467bd', '#8c564b', '#e377c2', '#7f7f7f', '#bcbd22', '#17becf']
plot_styles = {\
    'PID error': {
        'color':def_colors[0]
    },
    'PID error gt': {
        'color': def_colors[0],
        'alpha': 0.5,
        'lw': 4,
    },
    'PID Ierror': {
        'color':def_colors[1]
    },
    'PID Ierror max': {
        'color': def_colors[1],
        'ls' : '--',
        'alpha':0.5
    },
    'PID Ierror min': {
        'color': def_colors[2],
        'ls': '--',
        'alpha': 0.5
    },
}

class PIDControl(QMainWindow):
    def __init__(self,dev,parent = None):
        QMainWindow.__init__(self,parent)
        assert isinstance(dev,Gyro_dac_ctl)
        self.dev = dev
        self.ui = PIDControl_ui(self)
        self.time0 = time.time()
        self.query_timer = QtCore.QTimer(self)
        self.query_timer.setInterval(1000)
        self.query_timer.timeout.connect(self.query_dev)
        self.query_timer.start()
        def connect_float_value(w,name,coeff=1.):
            @QtCore.Slot(float)
            def set_handler(value):
                setattr(self.dev,name,value*coeff)
                #print(self.dev.__getattribute__(name))
            w.valueChanged[float].connect(set_handler)
            try:
                w.setValue(getattr(self.dev,name)/coeff)
            except:
                print(f'Error reading {name}')
        connect_float_value(self.ui.P, "PID_P",1)
        connect_float_value(self.ui.I, "PID_I",1)
        connect_float_value(self.ui.D, "PID_D",1)
        connect_float_value(self.ui.Ierror_max, "PID_Ierror_max",1000.)
        connect_float_value(self.ui.E2filter, "PID_E2_filter", 1)
        connect_float_value(self.ui.Tconfig, "T_config", 1)
        self.ui.PID_enable.stateChanged[int].connect(self.pid_enable)
        print(self.dev.PID_enable)
        self.ui.PID_enable.setChecked(self.dev.PID_enable)

        self.ui.Tset.valueChanged[float].connect(self.set_Tset)
        self.ui.Tset.setValue(self.dev.PID_Tset/1e3)
        self.devicePID_to_humanPID()
        self.ui.Kp.valueChanged.connect(self.humanPID_to_devicePID)
        self.ui.T_I.valueChanged.connect(self.humanPID_to_devicePID)
        self.ui.maxI_out.valueChanged.connect(self.humanPID_to_devicePID)
        self.ui.negative_feedback.stateChanged.connect(self.humanPID_to_devicePID)
        self.ui.clear_plots.clicked.connect(self.clear_plots)
        self.ui.reset_Ierror.clicked.connect(self.reset_integrator)
        self.ui.save.clicked.connect(self.save_values)
    @QtCore.Slot()
    def save_values(self):
        self.dev.save_values()
    @QtCore.Slot()
    def reset_integrator(self):
        self.dev.PID_Ierror = 0
    @QtCore.Slot()
    def clear_plots(self):
        self.ui.temp_graph.clear()
        self.ui.out_graph.clear()
        self.ui.error_graph.clear()
    @QtCore.Slot()
    def humanPID_to_devicePID(self):
        Kp = self.ui.Kp.value()
        T_I = self.ui.T_I.value()
        Imax = self.ui.maxI_out.value()
        is_neg = self.ui.negative_feedback.isChecked()

        Pdev = abs(Kp)
        Idev = abs(Pdev*Tsample/T_I)
        #T_I = abs(Pdev * Tsample / Idev)
        Idev_max = Imax
        if is_neg:
            Pdev = -Pdev
            Idev = -Idev
        print ( Pdev, Idev, Idev_max)
        self.ui.P.setValue(Pdev)
        self.ui.I.setValue(Idev)
        self.ui.Ierror_max.setValue(Idev_max)

    @QtCore.Slot()
    def devicePID_to_humanPID(self):
        Pdev = self.ui.P.value() # V/ mdeg
        Idev = self.ui.I.value() # V/mdeg
        Idev_max = self.ui.Ierror_max.value()

        Kp = abs(Pdev )
        Idev = Idev
        if Idev == 0.:
            Idev = 1e-6
        T_I = abs(Pdev*Tsample/Idev)
        Imax = abs(Idev_max)
        negative_feedback = Pdev<0
        self.ui.Kp.setValue(Kp)
        self.ui.T_I.setValue(T_I)
        self.ui.negative_feedback.setChecked(negative_feedback)
        self.ui.maxI_out.setValue(Imax)
    @QtCore.Slot(float)
    def set_Tset(self,value):
        self.dev.PID_Tset = int(value*1000)
    @QtCore.Slot(int)
    def pid_enable(self,val):
        print(1 if val else 0)
        self.dev.PID_enable = 1 if val else 0
    @QtCore.Slot()
    def query_dev(self):
        t = time.time() - self.time0

        T0   = float(self.dev.T0)/1e3
        Tset  = float(self.dev.PID_Tset)/1e3

        error = self.dev.PID_error
            #print(self.dev.dev.)

        error_gt = T0-Tset
        I = self.dev.PID_I
        limit = self.dev.PID_Ierror_max/1000.
        Iout = self.dev.PID_Ierror
        #print(error_gt, error,Ierror)
        out = self.dev.out_A
        stdE = np.sqrt(self.dev.PID_E2)
        #T1 = float(self.dev.T1) / 1e3
        self.ui.temp_graph.addPoint(t, T0, 'T0',dict(ls='-',color='r'))
        self.ui.temp_graph.addPoint(t, Tset, 'Tset', dict(ls='-', color='g'))
        self.ui.out_graph.addPoint(t,error*self.dev.PID_P, 'PID P out'      , plot_styles['PID error'].copy())
        #self.ui.error_graph.addPoint(t, error_gt, 'True PID error' , plot_styles['PID error gt'].copy())
        self.ui.out_graph.addPoint(t, Iout  , 'PID I out'     , plot_styles['PID Ierror'].copy())
        # self.ui.out_graph.addPoint(t, limit   , 'PID I out MAX' , plot_styles['PID Ierror max'].copy())
        # self.ui.out_graph.addPoint(t, -limit,   'PID I out MIN',  plot_styles['PID Ierror min'].copy())
        self.ui.out_graph.addPoint(t,out,'OUTA',dict(ls='-',c=def_colors[2]))
        self.ui.error_graph.addPoint(t,stdE, 'std(error)', dict(ls='-',c='k'))
        #self.ui.temp_graph.addPoint(t, T1, 'T1',dict(ls='-',color='g'))

if __name__ == "__main__":
    app = QApplication(sys.argv)

    with open('serial.txt', 'r') as f:
        devno = f.readline().strip()
    scpi_device = Gyro_dac_ctl(serial_no=int(devno[3:]))
    # scpi_device = Gyro_dac_ctl(serial_no=64)
    #scpi_device = Gyro_dac_ctl(host="papakura.lab64", port=9020)
    #scpi_device.de
    mainwindow = PIDControl(scpi_device)
    mainwindow.show()
    sys.exit(app.exec_())
