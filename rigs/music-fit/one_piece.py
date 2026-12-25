"""One unbroken stretch of music under a film, with one planned silence.   python3 one_piece.py  = a test with plain tones
Slide the start of the take so its own closing hit lands on the stop. No cuts: only slow swells. Sounds are arrays (2, samples), as in fit.py: load() there reads a file."""
import numpy as np
SR=48000
def onset(x,s,w=.14):
    """The start of the note nearest to second s, or as close as the search window allows."""
    a=max(0,int((s-w)*SR)); m=np.abs(x[:,a:int((s+w)*SR)]).mean(0); k=int(.006*SR); e=np.convolve(m,np.ones(k)/k,'same'); rise=e[2*k:]-e[:-2*k]
    return max(0,(a+int(np.argmax(rise))+k)/SR-.008)
def one_piece(take,length,start,stop,back,chord,swells=((0,0),),peak=.9):
    """start: second of the take for the first picture. stop, back: film seconds where the silence begins and ends.
    chord: second of the take with the last chord, it plays at `back`. swells: (film second, dB), joined by straight lines."""
    n,i,j=int(length*SR),int(stop*SR),int(back*SR); s=int(onset(take,start)*SR); c=int(onset(take,chord)*SR)
    if s+i>take.shape[1]: raise ValueError('the take is too short for this start')
    m=np.zeros((2,n)); m[:,:i]=take[:,s:s+i]; f=min(i,int(.25*SR)); m[:,i-f:i]*=np.linspace(1,0,f)
    m*=10**(np.interp(np.arange(n)/SR,*zip(*swells))/20); end=take[:,c:c+n-j]; m[:,j:j+end.shape[1]]+=end
    return m*peak/max(1e-9,np.abs(m).max())
def test():
    t=np.arange(20*SR)/SR; b=t%.5; x=.5*np.sin(2*np.pi*220*t)*np.exp(-6*b); x=np.stack([x,x])      # a note every half second
    assert abs(onset(x,4.03)-4)<.03
    y=one_piece(x,10,2.02,7.9,8.5,12,[(0,-4),(5,0)]); assert y.shape==(2,10*SR) and abs(np.abs(y).max()-.9)<1e-6
    assert np.abs(y[:,int(7.91*SR):int(8.49*SR)]).max()==0 and np.abs(y[:,int(8.5*SR):int(8.6*SR)]).max()>.3
    a,b=np.abs(y[:,:SR//2]).max(),np.abs(y[:,int(5*SR):int(5.5*SR)]).max(); assert a<b; print('one_piece.py: test ok')
if __name__=='__main__': test()
