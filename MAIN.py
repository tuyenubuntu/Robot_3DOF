from PyQt5 import QtWidgets,uic
from PyQt5.QtWidgets import QApplication, QWidget, QPushButton, QLabel, QVBoxLayout
from PyQt5 import QtCore
from PyQt5.QtGui import QIcon, QPixmap, QFont
from PyQt5.QtCore import QTimer, QTime, Qt
from PyQt5.QtGui import *
from PyQt5.QtWidgets import *
from PyQt5.QtCore import *

from scipy.spatial import distance as dist
from imutils import perspective
from imutils import contours
import argparse
import time
import cv2
from time import sleep
import numpy as np
import array as arr
import math
import sys
import serial
import os
from imutils.video import VideoStream
from imutils import face_utils
from PIL import Image
import imutils
from datetime import datetime
#---------------------------------------------------------------------------------------------
'''ref_width = 20  # in mm
xx = 0; yy = 0; hh = 0; ww = 0
dem = 0'''
#---------------------------------------------------------------------------------------------
#ser = serial.Serial('/dev/ttyUSB0',9600)
ser = serial.Serial('COM1',baudrate = 9600, timeout = 1)
print(ser.name)
vs = VideoStream(src=1).start()
#vs = cv2.VideoCapture(1)
cp = 0
sl_do = 0; sl_luc = 0; sl_lam = 0
mang = []*10
loai = 0; runn = 0
st = 0; mode = 0; g1 = 0; g2 = 0; bt = 0
mode_ht = 0; st_ht = 0
dem = 0
#---------------------------------------------------------------------------------------------


#---------------------------------------------------------------------------------------------
def Time(): 
    global status_str
    global status
    global sl_luc, sl_do, sl_lam, loai, runn, dem
    global st_ht, mode_ht,loai
    call.lb_luc.setText(str(sl_luc))
    call.lb_do.setText(str(sl_do))
    call.lb_lam.setText(str(sl_lam))
    if mode_ht == 0:
        call.BT_MODE.setText("MODE:AUTO")
        call.BT_MODE.setStyleSheet("background-color: rgb(0, 170, 255)")
    if mode_ht == 1:
        call.BT_MODE.setText("MODE: MANUAL")
        call.BT_MODE.setStyleSheet("background-color: rgb(255, 170, 0)")
    if st_ht == 0:
        call.lb_st.setStyleSheet("background-color: rgb(255, 255, 255)")
    if st_ht == 1:
        call.lb_st.setStyleSheet("background-color: rgb(85, 255, 0)")
    if st_ht == 2:
        call.lb_st.setStyleSheet("background-color: rgb(255, 0, 0)")
    
    # Đọc ảnh từ camera
    frame = vs.read()
    #frame = cv2.flip(frame,1)
    # chỉnh kích thước ảnh để tăng tốc độ xử lý
    frame = imutils.resize(frame, width=600)
    # Hiển thị các ảnh lên label liên tiếp như một video
    img = QImage(frame, frame.shape[1], frame.shape[0], QImage.Format_RGB888).rgbSwapped()
    pix = QPixmap.fromImage(img)
    call.lb_cam.setPixmap(pix)
    
    '''if st == 0:
        call.lb_ST.setStyleSheet("background-color: rgb(255, 0, 0)")
    elif st == 1:
        call.lb_ST.setStyleSheet("background-color: rgb(85, 255, 0)")'''
    #--------------------------------------Nhận dữ liệu--------------------------------------------
    if(ser.in_waiting > 0):
        
        s = ser.readline()          #Doc vao data
        data = s.decode()           # decode s
        data = data.rstrip()        # cut "\r\n" at last of string
        #print(data)                     #In ra man hinh       
        mang = data.split("|")
        mode_ht = int(mang[0])
        try:
            st_ht = int(mang[1])
        except:
            print("loi nhan du lieu 1")
        try:
            runn = int(mang[2])
        except:
            print("loi nhan du lieu 2")
        try:
            sl_luc = int(mang[3])
        except:
            print("loi nhan du lieu 3")
        try:
            sl_do = int(mang[4])
        except:
            print("loi nhan du lieu 4")
        try:
            sl_lam = int(mang[5])
        except:
            print("loi nhan du lieu 5")
    if runn == 1:
        #-----------------------------------------------------------------
        
        #cv2.imwrite("mau.jpg",frame)
        #img1 = cv2.imread("mau.jpg")
        img1 = frame
        img1 = img1[40:390,110:470]
        #runn = 0
        min_color = np.array([0, 0, 0])
        max_color = np.array([90, 90, 90])
        maskk = cv2.inRange(img1, min_color, max_color)
        im_bw = cv2.threshold(maskk, 100, 255, cv2.THRESH_BINARY_INV)[1]
        final = cv2.bitwise_and(img1, img1, mask = im_bw)
        ref_width = 20  # in mm
        xx = 0; yy = 0; hh = 0; ww = 0
        dom_hong = 0

        img2 = QImage(final, final.shape[1],final.shape[0],final.strides[0], QImage.Format_RGB888).rgbSwapped()
        pix2 = QPixmap.fromImage(img2)
        call.lb_im.setPixmap(pix2)
        dem = 0
        B = 0.0
        R = 0.0
        G = 0.0
        x = 0; y = 0
        for y in range(0, 340):
            y = y + 5 
            for x in range(0, 350):
                x = x + 5
                px = final[y][x]
                B = B + px[0]
                G = G + px[1]
                R = R + px[2]
                if px[0] != 0 or px[1] != 0 or px[2] != 0:
                    dem = dem + 1
        tb_B = B/dem
        tb_R = R/dem
        tb_G = G/dem
        print(dem)
        print("B: ", tb_B)
        print("R: ", tb_R)
        print("G: ", tb_G)
        print("******************************")
        
        if abs(tb_R - tb_G) < 10 and abs(tb_R - tb_B) < 10 and abs(tb_B - tb_G) < 10:
            loai = 2 #TRANG
        else:
            if tb_B > tb_R:
                loai = 0 #LAM
            if tb_R > tb_B:
                loai = 1 #DO
        
        #print("dem = ", dem)
        #--------------------------
        ser.write(b'g')
        ser.write(b'|');
        ser.write(str(loai).encode())
        ser.write(b'\r\n')
        ser.flush()
        if loai == 1:
            call.lb_mau.setText("ĐỎ")
            #print("DO")
        elif loai == 2:
            call.lb_mau.setText("TRẮNG")
            #print("LUC")
        elif loai == 0:
            call.lb_mau.setText("LAM")
            #print("LAM")
        runn = 0
    
#------------------------------------------------------------------#
def thoat():
    call.close()
    exit(app.exec())
#------------------------------------------------------------------#
def bt_mode():
    global mode, st
    mode = mode + 1
    if mode >= 2:
        mode = 0
    ser.write(b'a')
    ser.write(b'|')
    ser.write(str(mode).encode())
    ser.write(b'\r\n')
    ser.flush()
#------------------------------------------------------------------#
def bt_start():
    global st
    st = 1
    ser.write(b'b')
    ser.write(b'|')
    ser.write(str(st).encode())
    ser.write(b'\r\n')
    ser.flush()
#------------------------------------------------------------------#
def bt_stop():
    global st
    st = 2
    ser.write(b'b')
    ser.write(b'|')
    ser.write(str(st).encode())
    ser.write(b'\r\n')
    ser.flush()
#------------------------------------------------------------------#
def bt_th1():
    global g1
    g1 = 1
    ser.write(b'c')
    ser.write(b'|')
    ser.write(str(g1).encode())
    ser.write(b'\r\n')
    ser.flush()
    g1 = 0
#------------------------------------------------------------------#
def bt_th2():
    global g2
    g2 = 1
    ser.write(b'd')
    ser.write(b'|')
    ser.write(str(g2).encode())
    ser.write(b'\r\n')
    ser.flush()
    g2 = 0
#------------------------------------------------------------------#
def bt_th3():
    global g3
    g3 = 1
    ser.write(b'e')
    ser.write(b'|')
    ser.write(str(g3).encode())
    ser.write(b'\r\n')
    ser.flush()
    g3 = 0
#------------------------------------------------------------------#
def bt_bt():
    global bt
    bt = bt + 1
    if bt >= 2:
        bt = 0
    ser.write(b'f')
    ser.write(b'|')
    ser.write(str(bt).encode())
    ser.write(b'\r\n')
    ser.flush()
#------------------------------------------------------------------#
def bt_day():
    ser.write(b'h')
    ser.write(b'|')
    ser.write(b'1')
    ser.write(b'\r\n')
    ser.flush()
#------------------------------------------------------------------#
def bt_thu():
    ser.write(b'h')
    ser.write(b'|')
    ser.write(b'0')
    ser.write(b'\r\n')
    ser.flush()
#------------------------------------------------------------------#    
def doc_mau():
    global loai
    loai = 1
#------------------------------------------------------------------#
app=QtWidgets.QApplication([])
call=uic.loadUi("GUI.ui")
call.THOAT.clicked.connect(thoat)
call.BT_MODE.clicked.connect(bt_mode)
call.BT_START.clicked.connect(bt_start)
call.BT_STOP.clicked.connect(bt_stop)
call.BT_T1.clicked.connect(bt_th1)
call.BT_T2.clicked.connect(bt_th2)
call.BT_T3.clicked.connect(bt_th3)
call.BT_BT.clicked.connect(bt_bt)
call.BT_DAY.clicked.connect(bt_day)
call.BT_THU.clicked.connect(bt_thu)
call.timer = QTimer()
call.timer.timeout.connect(Time)
call.timer.start(50)
call.show()
app.exec()


    
