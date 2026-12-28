"""Independent FLAIR-inspired Level/Shape + ridge trend experiment; not an official FLAIR port."""
class LevelShapeRidge:
 def __init__(self,period=4,ridge=1.0):
  if period<2 or ridge<0:raise ValueError("period >=2 and ridge >=0 required")
  self.period,self.ridge=period,ridge
 def forecast(self,values,horizon=4):
  x=[float(v) for v in values];p=self.period
  if len(x)<2*p or horizon<1:raise ValueError("Need two complete periods and positive horizon")
  nfull=len(x)//p;cycles=[x[i*p:(i+1)*p] for i in range(nfull)]
  tail=cycles[-min(4,nfull):];profile=[sum(c[j] for c in tail)/len(tail) for j in range(p)]
  level=sum(profile)/p;shape=[v/level if level else 1 for v in profile]
  means=[sum(c)/p for c in cycles];n=len(means);mx=(n-1)/2;my=sum(means)/n
  denom=sum((i-mx)**2 for i in range(n))+self.ridge
  slope=sum((i-mx)*(v-my) for i,v in enumerate(means))/denom if denom else 0
  return [max(0,(my+slope*(n+j/p-mx))*shape[(len(x)+j)%p]) for j in range(horizon)]
