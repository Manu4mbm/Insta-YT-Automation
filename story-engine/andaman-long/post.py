import sys;sys.path.insert(0,'src')
from tl import FR,g
S={x[0]:x[2]/30 for x in FR};ts=lambda s:f'{int(s)//60}:{int(s)%60:02d}'
TITLE='अगर अंडमान भारत का न होता तो? समंदर का पानी हटाया तो निकले पहाड़!'
CH=[(0,'सवाल'),(S['b1'],'भारत का सबसे दक्षिणी सिरा'),(S['c1'],'समंदर का पानी हटा दें तो?'),(S['d1'],'नुक़सान 1: समंदर'),(S['e1'],'नुक़सान 2: मलक्का की चौकी'),(S['f1'],'जो टापू बिक गए'),(S['g1'],'काला पानी'),(S['h1'],'1943 का तिरंगा, 1944 की त्रासदी'),(S['i1'],'1947: जब सब दाँव पर था'),(S['j1'],'कोको द्वीप का दावा'),(S['k1'],'यहाँ के मूल निवासी'),(S['k4'],'2004 का भूकंप'),(S['l1'],'ग्रेट निकोबार की बहस'),(S['m1'],'तो भारत कैसा होता?')]
DESC='''नक्शे से बस ये छोटे-छोटे बिंदु मिटा दीजिए, और भारत से छह लाख वर्ग किलोमीटर समंदर, मलक्का की चौकी और देश का इकलौता सक्रिय ज्वालामुखी चला जाता है। 1947 में ये सच में होते-होते बचा था।

'''+'\n'.join(f'{ts(a)} {t}' for a,t in CH)+'''

आपको अंडमान का कौन-सा टापू सबसे अच्छा लगा? कमेंट में लिखिए।

स्रोत:
अंडमान-निकोबार प्रशासन, At a Glance 2025
PIB: 13.9.2024, 5.2.2019, 1.5.2026
UNESCO tentative lists 7053, 7023
Allen et al. 2008 (GSA); Down To Earth (Barren Island)
UN: India-Indonesia-Thailand Agreement, 22.6.1978
Gulf Times (Marine Department Malaysia); US EIA
AFPC; IDSA Journal of Defence Studies
Cambridge University Press (Chola expeditions); Lex.dk
The News Minute; Utsav, भारत सरकार
Live History India; Historic Alleys (1947 के रिकॉर्ड)
Andrew Selth, CityU Hong Kong (Coco Islands)
University of Colorado (Indira Point)
BW Businessworld 23.12.2026; Mongabay India; ThePrint/PTI 27.10.2025

नक्शा और ऊँचाई: Natural Earth, Terrain Tiles (AWS), NASA Blue Marble, Sentinel-2 cloudless 2016 by EOX (CC BY 4.0). ऊँचाई-गहराई बढ़ाकर दिखाई गई है; समुद्री क्षेत्र मोटे तौर पर है। चित्र और आवाज़ AI की मदद से बने हैं।

#अंडमान #IndiabyBharat #भारत'''
TAGS=['अंडमान निकोबार','Andaman Nicobar','what if Andaman was not in India','अगर अंडमान न होता','Andaman history Hindi','काला पानी','Cellular Jail','Barren Island volcano','Indira Point','Malacca Strait','Great Nicobar project','Coco Islands','1947 Andaman','Netaji Andaman 1943','India map 3D','India by Bharat']
if __name__=='__main__': print(len(TITLE),len(DESC.encode()),sum(len(t)+2 for t in TAGS));print(DESC[:900])
