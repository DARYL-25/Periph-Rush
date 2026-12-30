from zone import *; from vue import *; import cv2,shutil,time
def go(name,b,C,lvl=3):
    t=time.time(); U=box(*b,lvl); print(len(U),round(time.time()-t)); shutil.rmtree('/tmp/lyv/'+name,ignore_errors=True); print(dump(U,'/tmp/lyv/'+name)); shots(name,cams(C),'/tmp/m')
    I=[cv2.imread(f'/tmp/m{k}.png') for k in range(len(C))]; 
    if len(I)%2: I.append(I[0]*0)
    cv2.imwrite('/tmp/m.jpg',np.vstack([np.hstack(I[k:k+2]) for k in range(0,len(I),2)]))
if __name__=='__main__':
    print(pt('S',3347),pt('N',2440)); a=pt('S',3500); go('v2',(a[0]-130,a[2]-230,a[0]+130,a[2]+230),['S3347','S3347:35','N3000:-25','S3560:25'])
