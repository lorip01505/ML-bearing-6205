"""Digitalizzazione Fig. 3-5(c), H. Zhang 2021, CC BY 4.0, DOI 10.26190/unsworks/1601."""
from contatto import ROOT,D,np,pd
import pymupdf as pdf

def figura():
    doc=pdf.open(ROOT/'report/documentazione/public version.pdf')
    refs=[x[0] for x in doc[66].get_images() if x[2:4]==(1021,547)]
    assert len(refs)==1
    pix=pdf.Pixmap(doc,refs[0])
    rgb=np.frombuffer(pix.samples,dtype=np.uint8).reshape(547,1021,3).astype(float)
    # Tacche originali lette sul raster della figura. Coordinate PDF di pagina non utilizzate.
    X=np.polyfit([112,223,334.5,445.5,557,668,779.5,890.5],np.arange(8),1)
    Y=np.polyfit([497.5,451.35,405,358.85],[0,.05,.1,.15],1)
    x=np.arange(112,925); y=np.arange(356,500)[:,None]
    p=rgb[356:500,112:925,:]
    blue=(p[:,:,2]-p[:,:,0]).clip(min=0)
    # Baricentro del tratto blu. Una seconda lettura serve come controllo.
    score=blue*(255-p[:,:,0])
    ok=(blue.max(axis=0)>12)
    peso=score*(score>=.4*score.max(axis=0))
    r=(peso*y).sum(axis=0)/np.maximum(peso.sum(axis=0),1)
    z=np.interp(x,x[ok],r[ok])
    z2=np.interp(x,x[ok],(356+score.argmax(axis=0))[ok])
    a=pd.DataFrame({'x_mm':np.polyval(X,x),'d_mm':np.maximum(0,np.polyval(Y,z)),
                    'd_alt_mm':np.maximum(0,np.polyval(Y,z2)),'interpolato':~ok})
    a.to_csv(D/'profilo_zhang.csv',index=False)
    print(a.describe(), 'interpolati',sum(~ok),'delta',abs(a.d_mm-a.d_alt_mm).describe())
    return a
if __name__=='__main__': figura()
