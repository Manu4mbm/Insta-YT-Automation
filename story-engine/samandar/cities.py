import numpy as np,json,sys;sys.path.insert(0,'src')
from dem import ext,pxf
C=dict(Mumbai=(72.83,18.93),Thane=(72.97,19.2),Surat=(72.83,21.19),Bharuch=(72.99,21.7),Vadodara=(73.2,22.31),Ahmedabad=(72.58,23.02),Gandhinagar=(72.64,23.22),Bhavnagar=(72.15,21.76),Rajkot=(70.8,22.3),Jamnagar=(70.07,22.47),Bhuj=(69.67,23.24),Dwarka=(68.97,22.24),Somnath=(70.4,20.9),Panaji=(73.83,15.49),Mangaluru=(74.85,12.87),Kochi=(76.27,9.97),Tvm=(76.95,8.5),Chennai=(80.27,13.08),Puducherry=(79.83,11.94),Madurai=(78.12,9.92),Thanjavur=(79.13,10.78),Tirupati=(79.42,13.63),Vijayawada=(80.65,16.51),Vizag=(83.3,17.7),Bhubaneswar=(85.83,20.27),Puri=(85.83,19.81),Cuttack=(85.88,20.46),Kolkata=(88.36,22.57),Asansol=(86.98,23.68),Malda=(88.14,25.01),Siliguri=(88.43,26.71),Patna=(85.14,25.61),Gaya=(85.0,24.79),Bhagalpur=(86.98,25.25),Muzaffarpur=(85.39,26.12),Varanasi=(82.99,25.32),Prayagraj=(81.84,25.44),Lucknow=(80.95,26.85),Kanpur=(80.33,26.45),Agartala=(91.28,23.83),Guwahati=(91.74,26.18),Tezpur=(92.8,26.63),Jorhat=(94.2,26.75),Dibrugarh=(94.91,27.48),Silchar=(92.8,24.83),Shillong=(91.88,25.57),Dhaka=(90.4,23.8),Delhi=(77.21,28.61),Jaipur=(75.79,26.91),Bengaluru=(77.59,12.97),Hyderabad=(78.47,17.38),Nagpur=(79.09,21.15),Bhopal=(77.41,23.26),PortBlair=(92.74,11.67),Kavaratti=(72.64,10.57),Karachi=(67.0,24.86),Colombo=(79.86,6.93))
for k in('ind','guj','ben'):
    z,x0,x1,y0,y1=ext[k];W,H=(x1-x0+1)*256,(y1-y0+1)*256;h=np.memmap(f'data/{k}/h.f32',np.float32,'r',shape=(H,W));E=np.memmap(f'data/{k}/E.f32',np.float32,'r',shape=(H,W));o=[]
    r=3 if z==8 else 12
    for n,(lo,la) in C.items():
        x,y=pxf(k)(lo,la);x,y=int(x),int(y)
        if r<x<W-r and r<y<H-r: s=E[y-r:y+r+1,x-r:x+r+1];o.append(f'{n} h{np.median(h[y-r:y+r+1,x-r:x+r+1]):.0f} E{np.median(s):.0f} wet{100*(s<66).mean():.0f}%')
    print(k,'|',' | '.join(o))
