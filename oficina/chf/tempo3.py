import time, numpy as np
t=time.time(); a=np.random.rand(6_400_000); print('rand', round(time.time()-t,3)); t=time.time(); b=np.sqrt(a*a+1); print('sqrt', round(time.time()-t,3)); t=time.time(); b=a**.9; print('pow .9', round(time.time()-t,3)); t=time.time(); b=a**2; print('quad', round(time.time()-t,3))
x=np.random.rand(500_000,3); t=time.time(); y=x@np.array([.3,.59,.11]); print('matmul', round(time.time()-t,3))
