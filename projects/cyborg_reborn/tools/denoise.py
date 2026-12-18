"""Optional Intel Open Image Denoise 2, CPU only."""
import ctypes as c
import numpy as np
import os

def filter_image(image):
    path=os.getenv('OIDN_LIB')
    if not path:return image
    lib=c.CDLL(path);ptr=c.c_void_p
    lib.oidnNewDevice.restype=lib.oidnNewFilter.restype=ptr
    device=ptr(lib.oidnNewDevice(1));lib.oidnCommitDevice(device)
    f=ptr(lib.oidnNewFilter(device,b'RT'));img=np.ascontiguousarray(image,dtype='f');h,w,_=img.shape
    for name in [b'color',b'output']:
        lib.oidnSetSharedFilterImage(f,name,ptr(img.ctypes.data),3,*map(c.c_size_t,[w,h,0,0,0]))
    lib.oidnSetFilterBool(f,b'hdr',1);lib.oidnCommitFilter(f);lib.oidnExecuteFilter(f)
    msg=c.c_char_p();assert not lib.oidnGetDeviceError(device,c.byref(msg)),msg.value
    lib.oidnReleaseFilter(f);lib.oidnReleaseDevice(device);return np.maximum(0,img)
