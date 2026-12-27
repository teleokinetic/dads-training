from moves import *;import subprocess,cv2,sys,time,os
FPS=30;os.makedirs('out',exist_ok=True)
E5=lambda x:x*x*x*(x*(6*x-15)+10)
TH={'turn':1,'rock':.85,'fold':1,'bal':1,'box':.85,'bridge':1,'pivot':.75,'hinge':.9,'split':1,'carry':0}
for k in (sys.argv[1].split(',') if len(sys.argv)>1 else M):
    t0=time.time();tl=M[k][4];tot=sum(a for a,_,_ in tl);n=round(tot*FPS);nb=max(1,round(tot/3.6))
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','720x540','-r',str(FPS),'-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-profile:v','high','-crf','21','-preset','slow','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-movflags','+faststart',f'out/{k}.mp4'],stdin=subprocess.PIPE)
    for i in range(n):
        t=i/FPS
        for d,a,b in tl:
            if t<d-1e-9: q=a+(b-a)*(E5(t/d) if k!='carry' else t/d);break
            t-=d
        BR[0]=np.sin(2*np.pi*nb*i/n);im=frame(k,q,np.sin(2*np.pi*2*i/n))
        if i==0:cv2.imwrite(f'out/{k}.jpg',im[:,:,::-1],[1,86])
        p.stdin.write(im.tobytes())
    p.stdin.close();p.wait();BR[0]=0
    cv2.imwrite(f'out/{k}-t.png',frame(k,TH[k])[:,:,::-1]);print(k,n,round(time.time()-t0),os.path.getsize(f'out/{k}.mp4'),flush=True)
