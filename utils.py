# -*- coding: UTF-8 -*-

import time
from win32 import win32api, win32gui, win32print
from win32.lib import win32con
import cv2
import numpy as np
import time
import ctypes
import ctypes.wintypes as wintypes
import win32con,win32ui
import mss

def exists(path,qwq=0.85,RGB=False):
    img=prtsc()
    
    #cv2.imshow('img',img)
    #cv2.waitKey(0)
    gr=cv2.cvtColor(img,cv2.COLOR_BGR2GRAY)
    temp=cv2.imread(path)
    grt=cv2.cvtColor(temp,cv2.COLOR_BGR2GRAY)

    result=cv2.matchTemplate(gr,grt,cv2.TM_CCOEFF_NORMED)
    (minVal,maxVal,minLoc,maxLoc)=cv2.minMaxLoc(result)
    #afalogger.info(path+str(maxVal))
    if maxVal<=qwq:
        #afalogger.info(path+' not exist')
        return False
    if RGB==False:
        print(path+' exist',maxVal)
        return True
    b,g,r=cv2.split(img)
    bt,gt,rt=cv2.split(temp)
    rb=cv2.matchTemplate(b,bt,cv2.TM_CCOEFF_NORMED)
    rg=cv2.matchTemplate(g,gt,cv2.TM_CCOEFF_NORMED)
    rr=cv2.matchTemplate(r,rt,cv2.TM_CCOEFF_NORMED)
    #afalogger.info(path+' '+str(rb[maxLoc[1],maxLoc[0]])+' '+str(rg[maxLoc[1],maxLoc[0]])+' '+str(rr[maxLoc[1],maxLoc[0]]))
    if rb[maxLoc[1],maxLoc[0]]<=qwq or rg[maxLoc[1],maxLoc[0]]<=qwq or rr[maxLoc[1],maxLoc[0]]<=qwq:
        #afalogger.info(path+'not exist')
        return False
    else:
        print(path+'exist',maxVal)
        return True
    
def touch(path):
    left,right,top,bottom,rate=windowpos()
    #print(rate)
    img=prtsc()
    gr=cv2.cvtColor(img,cv2.COLOR_BGR2GRAY)
    temp=cv2.imread(path)
    grt=cv2.cvtColor(temp,cv2.COLOR_BGR2GRAY)

    result=cv2.matchTemplate(gr,grt,cv2.TM_CCOEFF_NORMED)
    (minVal,maxVal,minLoc,maxLoc)=cv2.minMaxLoc(result)
    if maxVal<=0.8:
        print("不存在",path,maxVal)
        return
    #ctypes.windll.user32.SetCursorPos(int(maxLoc[0]),int(maxLoc[1]))
    ctypes.windll.user32.SetCursorPos(int((maxLoc[0]+len(temp[0])//2+left)/rate),int((maxLoc[1]+len(temp)//2+top)/rate))
    #print(maxLoc[0],left,int((maxLoc[0]+len(temp[0])//2+left)/rate))
    time.sleep(0.3)
    ctypes.windll.user32.mouse_event(0x2)
    time.sleep(0.05)
    ctypes.windll.user32.mouse_event(0x4)
    time.sleep(0.2)
    ctypes.windll.user32.SetCursorPos(0,0)

key_map={
    "1": 49, "2": 50, "3": 51, "4": 52, "5": 53, "6": 54, "7": 55, "8": 56, "9": 57, "0": 48,
    'F1': 112, 'F2': 113, 'F3': 114, 'F4': 115, 'F5': 116, 'F6': 117, 'F7': 118, 'F8': 119,
    'F9': 120, 'F10': 121, 'F11': 122, 'F12': 123, 'F13': 124, 'F14': 125, 'F15': 126, 'F16': 127,
    "A": 65, "B": 66, "C": 67, "D": 68, "E": 69, "F": 70, "G": 71, "H": 72, "I": 73, "J": 74,
    "K": 75, "L": 76, "M": 77, "N": 78, "O": 79, "P": 80, "Q": 81, "R": 82, "S": 83, "T": 84,
    "U": 85, "V": 86, "W": 87, "X": 88, "Y": 89, "Z": 90,
    'BACKSPACE': 8, 'TAB': 9, 'TABLE': 9, 'CLEAR': 12,
    'ENTER': 13, 'SHIFT': 16, 'CTRL': 17,
    'CONTROL': 17, 'ALT': 18, 'ALTER': 18, 'PAUSE': 19, 'BREAK': 19, 'CAPSLK': 20, 'CAPSLOCK': 20, 'ESC': 27,
    'SPACE': 32, 'SPACEBAR': 32, 'PGUP': 33, 'PAGEUP': 33, 'PGDN': 34, 'PAGEDOWN': 34, 'END': 35, 'HOME': 36,
    'LEFT': 37, 'UP': 38, 'RIGHT': 39, 'DOWN': 40, 'SELECT': 41, 'PRTSC': 42, 'PRINTSCREEN': 42, 'SYSRQ': 42,
    'SYSTEMREQUEST': 42, 'EXECUTE': 43, 'SNAPSHOT': 44, 'INSERT': 45, 'DELETE': 46, 'HELP': 47, 'WIN': 91,
    'WINDOWS': 91, 'NMLK': 144,
    'NUMLK': 144, 'NUMLOCK': 144, 'SCRLK': 145,
    ']':221,';':186}
def release_key(key_code):
    win32api.keybd_event(key_code, win32api.MapVirtualKey(key_code, 0), win32con.KEYEVENTF_KEYUP, 0)
def press_key(key_code):
    win32api.keybd_event(key_code, win32api.MapVirtualKey(key_code, 0), 0, 0)
def press_and_release_key(key_code,delay=0.1):
    press_key(key_code)
    time.sleep(delay)
    release_key(key_code)
def pressKey(key,delay=0.1):
    #print('press:',key)
    if isinstance(key,str):
        press_and_release_key(key_map[key.upper()],delay)
    elif isinstance(key,int):
        press_and_release_key(key,delay)


def active():# 窗口置顶 
    hwnd=win32gui.FindWindow('DagorWClass',None) 
    win32gui.ShowWindow(hwnd,win32con.SW_SHOWNORMAL) 
    win32gui.SetForegroundWindow(hwnd)
    time.sleep(0.2)
def get_window_rect(hwnd):
    try:
        f = ctypes.windll.dwmapi.DwmGetWindowAttribute
    except WindowsError:
        f = None
    if f:
        rect = wintypes.RECT()
        DWMWA_EXTENDED_FRAME_BOUNDS = 9
        f(wintypes.HWND(hwnd),
          wintypes.DWORD(DWMWA_EXTENDED_FRAME_BOUNDS),
          ctypes.byref(rect),
          ctypes.sizeof(rect)
          )
        return rect.left+2, rect.top+2, rect.right-2, rect.bottom-2
def windowpos():
    """获取缩放后的分辨率"""
    sX = win32api.GetSystemMetrics(0)   #获得屏幕分辨率X轴
    sY = win32api.GetSystemMetrics(1)   #获得屏幕分辨率Y轴

    """获取真实的分辨率"""
    hDC = win32gui.GetDC(0)
    w = win32print.GetDeviceCaps(hDC, win32con.DESKTOPHORZRES)  # 横向分辨率
    h = win32print.GetDeviceCaps(hDC, win32con.DESKTOPVERTRES)  # 纵向分辨率

    # 缩放比率
    screen_scale_rate = round(w / sX, 2)

    #获取句柄
    hwnd=win32gui.FindWindow('DagorWClass',None)
    #获取窗口左上角和右下角坐标
    left, top, right, bottom = get_window_rect(hwnd)
    return (left,right,top,bottom,screen_scale_rate)
class screen_shot:
    def __init__(self):
        hwnd=win32gui.FindWindow('DagorWClass',None)
        left, top, right, bottom = get_window_rect(hwnd)
        self.sct = mss.mss()
        self.mon = {"top": top, "left":left, "width": right-left, "height": bottom-top}
        self.last_shot_time = time.time()
        self.img = cv2.cvtColor(np.asarray(self.sct.grab(self.mon)), cv2.COLOR_BGRA2BGR)
    def __call__(self,refresh=False):
        # 每秒最多截图20次
        t=time.time()
        if t-self.last_shot_time<0.05 and not refresh:
            return self.img
        self.last_shot_time = t
        self.img = cv2.cvtColor(np.asarray(self.sct.grab(self.mon)), cv2.COLOR_BGRA2BGR)
        return self.img.copy()
prtsc=screen_shot()
