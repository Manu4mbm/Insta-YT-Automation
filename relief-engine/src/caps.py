import json
s=json.load(open('audio/segs.json'));segs,T=s['segs'],s['T']
def mp(t):
    a=0
    for x,y in segs:
        if t<=y: return (a+max(0,t-x))/T
        a+=y-x
    return a/T
raw=json.load(open('audio/words.json'));raw=raw.get('words',raw) if isinstance(raw,dict) else raw
w=[[x['text'],round(mp(x['start']),2),round(mp(x['end']),2)] for x in raw if x.get('type','word')=='word' and not any(k in x['text'] for k in '[]') and x['text'] not in('calm',)]
print(len(w),' '.join(f'{a}@{b}' for a,b,c in w))
# phrases
P=["अगर हिमालय अचानक|ग़ायब हो जाए,|तो क्या होगा?|सबसे पहले टूटेगी|ठंड की दीवार।|मध्य एशिया की|बर्फ़ीली हवाएँ,|सीधे उत्तर भारत के|मैदानों में उतर आएँगी।|फिर बिगड़ेगा मानसून।|दो हज़ार दस की|एक रिसर्च के मुताबिक,|यही पहाड़ भारत की|गर्म, नम हवा को,|उत्तर की ठंडी, सूखी|हवा से अलग रखते हैं।|ये हटे,|तो बारिश कमज़ोर।|फिर नदियाँ।|सिंधु, गंगा,|ब्रह्मपुत्र।|बर्फ़ ही नहीं बची,|तो गर्मियों में|धार पतली।|और उत्तर भारत के|खेतों की उपजाऊ मिट्टी?|उसका बड़ा हिस्सा भी,|यही नदियाँ पहाड़ों से|लाई हैं।|पर अच्छी ख़बर ये है,|कि हिमालय आज भी|बढ़ रहा है।|क्योंकि भारत हर साल,|क़रीब पाँच सेंटीमीटर,|उत्तर की ओर|खिसक रहा है।|फिर भी, ज़रा सोचिए..."][0].split('|')
i=0;C=[]
for p in P:
    q=p.split();seg=w[i:i+len(q)];assert [a for a,_,_ in seg]==q,(q,seg);C.append(seg);i+=len(q)
assert i==len(w)
json.dump(C,open('audio/caps.json','w'),ensure_ascii=False)
