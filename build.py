import lzma, os, subprocess, sys, tempfile

SRC = sys.argv[1] if len(sys.argv) > 1 else "badapple.mp4"
FPS, W, H = 30, 80, 30

raw = subprocess.run(["ffmpeg", "-v", "error", "-i", SRC, "-vf", f"fps={FPS},scale={W}:{H}:flags=area,format=gray",
                      "-f", "rawvideo", "-"], check=True, capture_output=True).stdout
bits = "".join("1" if b > 127 else "0" for b in raw)
VID = lzma.compress(int(bits, 2).to_bytes(len(bits) // 8, "big"), format=lzma.FORMAT_ALONE, preset=9 | lzma.PRESET_EXTREME)

m4a = os.path.join(tempfile.mkdtemp(), "a.m4a")
for codec in (["-c:a", "aac_at", "-profile:a", "4", "-b:a", "32k"], ["-c:a", "aac", "-b:a", "48k"]):
    if subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", SRC, "-vn", "-ac", "1", "-af", "atrim=start=0.05,asetpts=PTS-STARTPTS",
                       *codec, m4a]).returncode == 0:
        break
AUD = open(m4a, "rb").read()

A = bytes(c for c in range(1, 128) if c not in (10, 13, 39, 92))
B, M, K = len(A), 13, 15
def enc(data):
    data += bytes(-len(data) % M); o = bytearray()
    for i in range(0, len(data), M):
        v = int.from_bytes(data[i:i + M], "big")
        for _ in range(K):
            v, r = divmod(v, B); o.append(A[r])
    return o.decode()

# The player below is what ends up hidden in the emoji. The ctypes block only plays the soundtrack:
# it loads Apple's AVFoundation framework (built into macOS) and calls AVAudioPlayer through the
# Objective-C runtime, so no third-party packages are needed. Each video frame is picked from the
# player's currentTime, keeping picture and sound in sync. Off macOS it falls back to ffplay/mpv.
player = f"""
import lzma,os,sys,time,shutil,tempfile,subprocess as P
A=bytes(c for c in range(1,128)if c not in(10,13,39,92));R={{c:i for i,c in enumerate(A)}}
def d(s,n):
 s=s.encode();b=bytearray()
 for i in range(0,len(s),{K}):
  v=0
  for c in reversed(s[i:i+{K}]):v=v*{B}+R[c]
  b+=v.to_bytes({M},'big')
 return bytes(b[:n])
F=lzma.decompress(d(V,{len(VID)}));n={W*H//8};o=sys.stdout.write
w=os.path.join(tempfile.gettempdir(),'badapple.m4a');open(w,'wb').write(d(U,{len(AUD)}));p=a=None
try:
 import ctypes as C;j=C.cdll.LoadLibrary('/usr/lib/libobjc.A.dylib');C.cdll.LoadLibrary('/System/Library/Frameworks/AVFoundation.framework/AVFoundation')
 j.objc_getClass.restype=j.sel_registerName.restype=C.c_void_p
 def m(x,s,*v,r=C.c_void_p,t=()):return C.CFUNCTYPE(r,C.c_void_p,C.c_void_p,*t)(('objc_msgSend',j))(x,j.sel_registerName(s),*v)
 u=m(j.objc_getClass(b'NSURL'),b'fileURLWithPath:',m(j.objc_getClass(b'NSString'),b'stringWithUTF8String:',w.encode(),t=(C.c_char_p,)),t=(C.c_void_p,))
 a=m(m(j.objc_getClass(b'AVAudioPlayer'),b'alloc'),b'initWithContentsOfURL:error:',u,None,t=(C.c_void_p,C.c_void_p))
 if not a or not m(a,b'play',r=C.c_bool):a=None
except Exception:a=None
if a:
 k=lambda:m(a,b'currentTime',r=C.c_double)if m(a,b'isPlaying',r=C.c_bool)else 1e9
else:
 for c in(['ffplay','-nodisp','-autoexit','-loglevel','quiet',w],['mpv','--no-video','--really-quiet',w],['afplay',w]):
  if shutil.which(c[0]):p=P.Popen(c,stdout=P.DEVNULL,stderr=P.DEVNULL);break
 T=time.time();k=lambda:time.time()-T
o('\\x1b[?25l\\x1b[2J');L=-1;N=len(F)//n
try:
 while 1:
  q=k();i=int(q*{FPS})
  if i>=N:break
  if i!=L:
   L=i;t=bin(int.from_bytes(F[i*n:i*n+n],'big')|1<<{W*H})[3:].translate({{48:32,49:9608}})
   o('\\x1b[H'+'\\n'.join(t[e:e+{W}]for e in range(0,{W*H},{W})));sys.stdout.flush()
  time.sleep(max(.002,(i+1)/{FPS}-k()))
except KeyboardInterrupt:pass
o('\\x1b[0m\\x1b[?25h\\n')
if a:m(a,b'stop',r=None)
if p:p.terminate()
"""
prog = ("V='" + enc(VID) + "'\nU='" + enc(AUD) + "'" + player).encode()
apple = "🍎" + "".join(chr(0xFE00 + c) if c < 16 else chr(0xE0100 + c) for c in prog)
assert apple.encode("u32")[8::4] == prog
open("badapple.py", "w", encoding="utf-8-sig").write("exec(\"" + apple + "\".encode('u32')[8::4])\n")
