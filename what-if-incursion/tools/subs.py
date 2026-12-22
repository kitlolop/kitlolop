"""Thai and English .srt files, timed from build/words.json. Each cue: line, first word index, Thai, English."""
import json,sys
W=json.load(open('build/words.json')); L={}
for w in W['words']: L.setdefault(w['line'],[]).append(w)
C=[(0,'What','จะเกิดอะไรขึ้น ถ้ามีโลกอีกใบโผล่ขึ้นมาบนท้องฟ้า','What if another Earth appeared in our sky?'),
(1,'Marvel','Marvel เรียกสิ่งนี้ว่า Incursion','Marvel calls that an incursion:'),(1,'two','สองจักรวาลชนกัน โดยมีโลกเป็นจุดปะทะ','two universes, colliding at Earth.'),
(2,'The','ในคอมิก คุณมีเวลาแปดชั่วโมง','The comics give you eight hours.'),
(3,'Hold','ลองเหยียดแขนกำหมัดดู มันจะดูใหญ่ประมาณนั้น','Hold out your fist. It would look that big.'),
(4,'And','และที่ไหนสักแห่งบนนั้น อาจมีคุณอีกคนกำลังมองกลับมา','And somewhere on it, another you might be staring back.'),
(5,'Right','ตอนนี้มันเข้ามาใกล้ด้วยความเร็วแค่วิ่งเหยาะๆ',"Right now, it's closing in at a jog."),
(6,'But','แต่แรงโน้มถ่วงไม่เคยปล่อยมือ','But gravity never lets go.'),
(7,'It','มันดึงน้ำขึ้นน้ำลงแรงกว่าดวงจันทร์หลายพันเท่า','It pulls our tides thousands of times harder than the Moon does.'),
(8,'Hours','หลายชั่วโมงต่อมา ทะเลท่วมชายฝั่ง','Hours later, oceans climb the coasts.'),(8,'Then','แล้วพื้นดินก็เริ่มแตก','Then the ground cracks.'),
(9,'One','เหลือหนึ่งนาที','One minute left.'),(9,'Right','ถ้าอยู่ใต้มันพอดี คุณจะหนักไม่ถึงครึ่ง',"Right beneath it, you'd weigh less than half."),(9,'Finally','ในที่สุดก็ดังก์ได้แล้ว','Finally, you can dunk.'),
(10,'Contact','ปะทะ','Contact.'),(10,'Thirty-seven','ที่สามหมื่นเจ็ดพันกิโลเมตรต่อชั่วโมง','Thirty-seven thousand kilometers an hour.'),
(11,'In','ในคอมิก ทั้งสองจักรวาลดับสูญ','In the comics, both universes die.'),(11,'In2','แต่ในฟิสิกส์จริง โลกสองใบจะหลอมรวมเป็นใบเดียว','In real physics, two Earths melt into one.'),
(12,'Okay','โอเค หายใจก่อน','Okay, breathe.'),(12,'Other','จักรวาลอื่นอาจไม่มีอยู่จริงด้วยซ้ำ','Other universes might not even exist.'),
(13,'But','แต่ครั้งหนึ่ง ดาวขนาดเท่าดาวอังคารน่าจะเคยชนโลกมาแล้ว','But a Mars-sized world probably hit Earth once.'),
(14,'And','แล้วซากล่ะ ยังอยู่บนฟ้าของเรา','And the wreckage? Still in our sky.'),(14,'We','เราเรียกมันว่าดวงจันทร์','We call it the Moon.')]
def st(l,w): return [x['s'] for x in L[l] if x['w'].strip('.,?:').lower()==w.rstrip('2').lower()][1 if w.endswith('2') else 0]
S=[st(c[0],c[1]) for c in C]; tc=lambda s:'%02d:%02d:%02d,%03d'%(s//3600,s%3600//60,s%60,round(s%1*1000)%1000)
out=sys.argv[1]
for k,n in ((2,'th'),(3,'en')):
    b=[]
    for i,c in enumerate(C):
        e=min(S[i]+5,S[i+1]-.04 if i+1<len(C) else 57.0); b.append(f"{i+1}\n{tc(S[i])} --> {tc(e)}\n{c[k]}\n")
    open(f'{out}/what-if-incursion_{n}.srt','w',encoding='utf-8').write('\n'.join(b))
print('\n'.join(f'{a:.2f}' for a in S).replace('\n',' '))
