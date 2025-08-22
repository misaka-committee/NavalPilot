from win32.lib import win32con
import cv2
import numpy as np
import time
import ctypes
import json
import requests
import random
import math
from utils import prtsc,exists,touch,pressKey,press_key,release_key,active,windowpos
from rapidocr import EngineType, LangDet, ModelType, OCRVersion, RapidOCR
engine = RapidOCR(
    params={
        "Det.engine_type": EngineType.ONNXRUNTIME,
        "Det.lang_type": LangDet.EN,
        "Det.model_type": ModelType.MOBILE,
        "Det.ocr_version": OCRVersion.PPOCRV4
    }
)

import logging
logging.basicConfig(level=logging.INFO)
#global
rate=0



SHIFTed=False
class obj:
    def __init__(self,re):
        self.x=re['x']
        self.y=re['y']
        self.pos=np.array([re['x'],re['y']])
        self.icon=re['icon']
        self.icon_bg = re['icon_bg']
        self.color=re['color[]']
        self.type=re['type']
    def isred(self):
        return self.color[0]>200 and self.color[1]<10 and self.color[2]>150
    def isair(self):
        return self.type=='aircraft'
    def isground(self):
        return self.type=='ground_model'
    def targeted(self):
        return self.icon_bg!='none'
    def isplayer(self):
        return self.icon=='Player'

class list8111:
    def __init__(self):
        try:
            self.list=[]
            re=json.loads(requests.get(r"http://127.0.0.1:8111/map_obj.json").text)
            for i in re:
                if i['type'] in ['aircraft','ground_model']:
                    self.list.append(obj(i))
            re=json.loads(requests.get(r"http://127.0.0.1:8111/map_info.json").text)
            self.mapsize=re['grid_size'][0]
        except:
            logging.error("8111 port error")
    def update(self):
        self.__init__()
    def red_air(self):
        self.update()
        air=[]
        for i in self.list:
            if i.isred() and i.isair():
                air.append(i)
        return air
    def red_ground(self):
        self.update()
        ground=[]
        for i in self.list:
            if i.isred() and i.isground():
                ground.append(i)
        return ground
    def player(self):
        for i in self.list:
            if i.isplayer():
                return i
    def target(self):
        self.update()
        for i in self.list:
            if i.targeted():
                return i
        return None
    def has_ground_target(self):
        self.update()
        for i in self.list:
            if i.targeted() and i.isair():
                return True
        return False
    def has_ground_target(self):
        self.update()
        for i in self.list:
            if i.targeted() and i.isground():
                return True
        return False
    def target_vel(self):
        try:
            first_target_pos=self.target().pos
            first=time.time()
            time.sleep(0.1)
            return np.linalg.norm(self.target().pos-first_target_pos)/(time.time()-first)*self.map_size*3600
        except:
            logging.error("target_velocity error")
            return None
    def angle(self,aim):
        ang=180 * math.atan2((aim.x - self.player().x), -(aim.y - self.player().y)) / math.pi
        if ang<0:
            ang+=360
        return ang
    def distance(self,aim):
        return np.linalg.norm(aim.pos-self.player().pos)*self.mapsize
    def show(self):
        for i in self.list:
            logging.info(i.type,i.pos)


def lim(x):
    le=math.sqrt(x[0]*x[0]+x[1]*x[1])
    if le<=200:
        return x
    return (int(x[0]*200/le),int(x[1]*200/le))

def check_death():
    return exists(r'./img/return.png') or exists(r'./img/hangar.png') or exists(r'./img/takepart.png') or exists(r'./img/ok.png',RGB=True) or exists(r'./img/X.png')


def autoaim():
    # active()
    global players,rate
    left,right,top,bottom,rate=windowpos()

    for i in range(3):
        pressKey('S')
        time.sleep(0.1)
    players=list8111()

    while check_death()==False:
        #to find ground
        while (not players.has_ground_target()) and (grounds:=players.red_ground()):
            
            grounds = sorted(grounds,key=players.distance)
            # distance=players.distance(grounds[i])
            # ang = players.angle(grounds[i])
            # logging.info(f'Search: distance:{distance}, ang:{ang}')
            # time.sleep(0.1)
            if len(grounds)>1:
                i=0
                logging.info(f'Search term {i}')
                distance=players.distance(grounds[i])
                ang = players.angle(grounds[i])
                singleSearch(ang)

                pressKey('X')
                time.sleep(0.1)
                if tar:=players.target():
                    if tar.isground():
                        radar_lock_fire()
                # ctypes.windll.user32.mouse_event(0x1, 0, int(600 / rate))
                time.sleep(0.1)


        if players.has_ground_target():
            ang = players.angle(players.target())
            singleSearch(ang)
            radar_lock_fire()
def shift(shift=True,z=True):
    global SHIFTed
    if SHIFTed==shift:
        return
    if SHIFTed==False:
        pressKey("SHIFT",0.2)
        if z:
            pressKey("Z",0.2)
        SHIFTed=True
        return
    if SHIFTed==True:
        pressKey("SHIFT",0.2)
        pressKey("Z",0.2)
        time.sleep(0.2)
        SHIFTed=False 
        return
def move_target_offset():
    try:
        img=prtsc()
        lower_pink= np.array([150, 100 , 190])
        upper_pink = np.array([160, 185, 255])
        # 红色可能跨越HSV的0度，所以需要两段范围
        lower_pink2 = np.array([150, 95, 190])
        upper_pink2 = np.array([170, 155, 255])
        # 转换到HSV颜色空间
        hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
        

        #mask 边缘区域和小地图以防异常
        hsv[:10]=0
        hsv[-10:]=0
        hsv[:,:10]=0
        hsv[:,-10:]=0
        # 小地图
        hsv[-232:,-232:]=0
        # 船只指示
        hsv[-530:,976:]=0
        # 火控
        hsv[-670:-540,50:180]=0
        # 胜利点637,99->846,114
        hsv[99-766:114-766,636:846]=0
        # 战区604,114->674,136
        hsv[114-766:136-766,604:674]=0

        mask1 = cv2.inRange(hsv, lower_pink, upper_pink)
        mask2 = cv2.inRange(hsv, lower_pink2, upper_pink2)
        mask = mask1 & mask2 # 合并两个红色范围
        mask_white=(hsv==np.array([0,0,255])).all(-1).astype(np.uint8)
        kernel = np.ones((5, 5), np.uint8)
        mask = cv2.dilate(mask, kernel, iterations=1)
        mask_white = cv2.dilate(mask_white, kernel, iterations=1)
        mask=(mask_white&mask)
        if SHIFTed:
            center=[640, mask.shape[0]-360] # 瞄准中心点，屏幕中心
        else:
            center=[640, mask.shape[0]-520]
        count_threshold=20
        mask_x=mask.sum(axis=0)
        ids_x=np.where(mask_x>count_threshold)[0]
        # target_x=int(ids_x.mean())
        target_x=np.argmax(mask_x)
        mask_y=mask.sum(axis=1)
        ids_y=np.where(mask_y>count_threshold)[0]


        diffs = np.diff(ids_y)

        if np.max(diffs) > 1:
            split_index = np.argmax(diffs)
            peak1_end_y = ids_y[split_index]
            peak2_start_y = ids_y[split_index + 1]
            gap_span = peak2_start_y - peak1_end_y
            target_y = peak1_end_y + gap_span * 0.75
            target_y = int(target_y)

            offset_x = target_x - center[0]
            offset_y = target_y - center[1]
        # pydirectinput.move(offset_x,offset_y, relative=True)
        ctypes.windll.user32.mouse_event(0x1, int(offset_x / rate), int(offset_y / rate), 0, 0)
        # time.sleep(0.1)
        dist=math.sqrt(offset_x **2 + offset_y**2)
        time.sleep(dist / 2000)
        return dist
    except:
        logging.error(f'move_target_offset failed, cannot detect aim, SHIFTed={SHIFTed}')
        return None

def radar_lock_fire():

    global players

    while check_death()==False:
        if not players.has_ground_target():
            return
        vel=players.target_vel()
        logging.info(f"VEL is f{vel}")
        
        for _ in range(10):
            dist=move_target_offset()
            if dist==None:
                return
        else:
            if dist>30:
                return
        
        shift(True)
        fire_cannon_mirror()
        shift(False)
        # time.sleep(0.1)
    

def fire_cannon_mirror():
    shift(True)
    fail_count = 0
    check_count = 0
    while True:
        check_count += 1
        if check_count % 15 == 1:
            if not players.has_ground_target():
                logging.info('Fire:lose target')
                return
        # time.sleep(0.2)

        dist=move_target_offset()
        if dist==None:
            fail_count += 1
            if fail_count>= 4:
                return
            continue
        fail_count= 0
        
        if dist <= 10:
            # pydirectinput.click()
            # pydirectinput.move(random.randint(-2, 2), 0)
            ctypes.windll.user32.mouse_event(0x1, random.randint(-5, 5), 0, 0, 0)
            time.sleep(0.1)
            ctypes.windll.user32.mouse_event(0x2)
            # pydirectinput.mouseDown()
            time.sleep(0.1)
            # pydirectinput.mouseUp()
            ctypes.windll.user32.mouse_event(0x4)

        
def get_anglep():
    img=prtsc()
    lower_green = np.array([50, 100, 100])
    upper_green = np.array([80, 255, 255])
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    # 460,46->-460, 66
    text_img=hsv[46-766:61-766,460:-460]
    # 创建颜色掩码
    mask = cv2.inRange(text_img, lower_green, upper_green)
    CARDINAL_DIRECTIONS = {
        "W": 270,
        "N": 0,
        "E": 90,
        "S": 180
    }
    result = engine(mask,return_word_box=True)
    x_idx=result.boxes[:,:,0].mean(-1)
    angles=list(result.txts)
    for i,t in enumerate(angles):
        if t in CARDINAL_DIRECTIONS.keys():
            angles[i]=CARDINAL_DIRECTIONS[t]
        elif t.isdigit() and '.' not in t:
            angles[i]=-111 if int(t)%5 else int(t)
        else:
            angles[i]=-111
    angles=np.array(angles)
    trust_ids=[]
    for i in range(1,len(angles)-1):
        if (angles[i-1]+5)%360==(angles[i+1]-5)%360==angles[i]:
            trust_ids.extend([i-1,i,i+1])
    trust_ids=list(set(trust_ids))
    slope, intercept = np.polyfit(x_idx[trust_ids], angles[trust_ids], 1)
    return slope * 180 + intercept

def singleSearch(angle):
    shift(True,z=False)
    
    for _ in range(20):
        try:
            anglep=get_anglep()
        except:
            # pydirectinput.move(int(5*random.random()), 0)
            ctypes.windll.user32.mouse_event(0x1,int(5*random.random()/rate),0,0,0)
            continue
        
        d_angel=angle-anglep if abs(angle-anglep)<180 \
            else angle-anglep+(1-2*((angle-anglep)>0))*360
        logging.info(f'angle: {angle},anglep: {anglep},dangle: {d_angel}')
        if abs(d_angel)<4:
            #ctypes.windll.user32.mouse_event(0x1,0,random.randint(-10,10), 0, 0)
            break
        else:
            ctypes.windll.user32.mouse_event(0x1,int(10*d_angel/rate),0,0,0)
            # pydirectinput.move(int(2*d_angel), 0)
        time.sleep(0.1)
    shift(False)

def run():
    time.sleep(3)
    # active()
    while exists(r'./img/X.png'):
        touch(r'./img/X.png')
        time.sleep(1)   
    while exists(r'./img/battle2.png'):
        # active()
        touch(r'./img/battle2.png')
    time.sleep(1)
    if exists(r'./img/ok3.png'):
        touch(r'./img/ok3.png')
        time.sleep(30)
        return 'wait'
    while not exists(r'./img/takepart.png'):
        time.sleep(1)
    while True:
        time.sleep(10)
        if not exists(r'./img/takepart.png'):
            break
        touch(r'./img/takepart.png')
        time.sleep(10)
        autoaim()
    while not exists(r'./img/battle2.png'):
        time.sleep(2)
        if exists(r'./img/return.png'):
            touch(r'./img/return.png')
            continue
        if exists(r'./img/hangar.png'):
            touch(r'./img/hangar.png')
            continue
        if exists(r'./img/ok.png',RGB=True):
            touch(r'./img/ok.png')
            continue
        '''
        if exists(r'./img/order.png'):
            touch(r'./img/order.png')
            continue
        '''
        if exists(r'./img/yes2.png'):
            touch(r'./img/yes2.png')
            continue
        if exists(r'./img/cancel.png'):
            touch(r'./img/cancel.png')
            continue
        if exists(r'./img/finish.png'):
            touch(r'./img/finish.png')
            continue
        if exists(r'./img/spend.png'):
            touch(r'./img/spend.png')
            continue
        if exists(r'./img/X.png'):
            touch(r'./img/X.png')
            continue
        if exists(r'./img/research.png'):
            touch(r'./img/research.png')
            continue
        pressKey("ESC")
if __name__=='__main__':
    # active()
    # logging.info(obj(0))
    while True:
        run()
    # autoaim()
    # logging.info(lines)
    # logging.info(hough())
