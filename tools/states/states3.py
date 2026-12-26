# data/states.json from out13.json + out13b.json, with the words for each stop
import json,collections,os
B='./';SITE='./site/'
O=json.load(open(B+'out13.json'));Q=json.load(open(B+'out13b.json'));V=O['V'];STOP=O['stop']
T=[1950.07,1953.75,1956.84,1960.33,1961.97,1963.92,1966.84,1972.06,1975.37,1987.3,2000.85,2014.42,2019.83,2026.98]
W=[['26 January 1950', 27, 1, 'Nine of them were old British provinces. The rest had just been joined up from more than 500 princely lands. Goa was still Portuguese, Pondicherry French and Sikkim a kingdom.', 'The new republic'],
['1 October 1953', 28, 1, 'Andhra was cut out of Madras for the speakers of Telugu, the first state drawn for a language. Potti Sriramulu had fasted to death for it.', 'Andhra out of Madras'],
['1 November 1956', 14, 6, 'Parliament redrew the map by language. Hyderabad was shared out among its neighbours, and only 14 states were left.', 'The states redrawn by language'],
['1 May 1960', 15, 6, 'Bombay was divided by language into Gujarat and Maharashtra, after years of protest.', 'Bombay divided in two'],
['December 1961', 15, 8, 'Indian troops ended Portuguese rule in Goa, Daman and Diu. Dadra and Nagar Haveli had joined in August.', 'Goa becomes part of India'],
['1 December 1963', 16, 9, 'Nagaland was separated from Assam and became a state, the first in the hills of the north-east.', 'Nagaland out of Assam'],
['1 November 1966', 17, 10, 'Punjab was divided by language. Haryana became a state, the hills went to Himachal Pradesh, and Chandigarh became the capital of both Punjab and Haryana.', 'Punjab divided'],
['21 January 1972', 21, 9, 'Meghalaya, Manipur and Tripura became states, Mizoram and Arunachal Pradesh union territories. Madras had been called Tamil Nadu since 1969.', 'New states in the north-east'],
['16 May 1975', 22, 9, 'Sikkim, a kingdom under India’s protection, voted to join and became the 22nd state. Mysore had been called Karnataka since 1973.', 'Sikkim joins India'],
['February to May 1987', 25, 7, 'Mizoram, Arunachal Pradesh and Goa became states. Daman and Diu stayed a union territory.', 'Three territories become states'],
['November 2000', 28, 7, 'Three new states in one month: Chhattisgarh out of Madhya Pradesh, Uttaranchal out of Uttar Pradesh and Jharkhand out of Bihar.', 'Three new states in one month'],
['2 June 2014', 29, 7, 'Telangana was separated from Andhra Pradesh. Nearly all of it had been part of Hyderabad until 1956.', 'Telangana out of Andhra Pradesh'],
['31 October 2019', 28, 9, 'Jammu and Kashmir was divided into two union territories, one of them Ladakh.', 'Ladakh out of Jammu and Kashmir'],
['Today', 28, 8, 'Dadra and Nagar Haveli was joined with Daman and Diu in 2020, and Kerala has been called Keralam since August 2026.', 'India today']]
NOTE={'an': '=The islands have been governed from Delhi since 1950, as a union territory since 1956.',
'ap': 'It became the state of Andhra on 1 October 1953, the first one drawn for a language. From 1956 to 2014 Telangana was part of it.',
'ar': 'It was run as the North-East Frontier Agency until 1972 and then as a union territory. A state since 20 February 1987.',
'as': 'Nagaland left in 1963, and Meghalaya, Mizoram and Arunachal Pradesh in 1972.',
'br': 'Purulia and Islampur went to West Bengal in 1956, and Jharkhand became a state of its own in 2000.',
'ch': 'The city was built in the 1950s as the new capital of Punjab. It has been a union territory, and the capital of both Punjab and Haryana, since 1 November 1966.',
'cg': 'A state since 1 November 2000.',
'dn': '=In 1950 all of this land was under Portuguese rule. Dadra and Nagar Haveli got free in 1954 and joined India in 1961, as did Daman and Diu. They have been one union territory since 26 January 2020.',
'dl': '=Delhi was a small state until 1956 and has been a union territory since. It has had an assembly again since 1993.',
'ga': 'It came to India in December 1961 and was one union territory with Daman and Diu. A state since 30 May 1987.',
'gj': 'All of it was in Bombay from 1 November 1956, until Gujarat became a state on 1 May 1960.',
'hr': 'The two were joined on 1 November 1956, and Haryana became a state on 1 November 1966.',
'hp': 'Bilaspur joined in 1954 and the hills of Punjab on 1 November 1966. A state since 25 January 1971.',
'jk': '=Jammu and Kashmir was a state until 31 October 2019. Since then it has been a union territory, without Ladakh.',
'jh': 'A state since 15 November 2000.',
'ka': 'The parts were joined on 1 November 1956, under the name of Mysore. The state has been called Karnataka since 1973.',
'kl': 'Travancore-Cochin and Malabar were joined on 1 November 1956 and named Kerala. The state has been called Keralam since 25 August 2026.',
'la': 'A union territory since 31 October 2019.',
'ld': 'A union territory since 1 November 1956, called the Laccadive, Minicoy and Amindivi Islands until 1973.',
'mp': 'The parts were joined on 1 November 1956, while Nagpur and the land around it went to Bombay. Chhattisgarh became a state of its own in 2000.',
'mh': 'The parts were joined in the state of Bombay on 1 November 1956. Maharashtra has been a state since 1 May 1960.',
'mn': 'A union territory from 1956, a full state since 21 January 1972.',
'ml': 'It was made a state within Assam in 1970, and a state of its own on 21 January 1972.',
'mz': 'A union territory from 21 January 1972, a state since 20 February 1987.',
'nl': 'A state since 1 December 1963.',
'od': 'It was called Orissa until 2011.',
'py': 'India has governed it since November 1954. It was called Pondicherry until 2006.',
'pb': 'The two were joined on 1 November 1956. Haryana and the hills left ten years later.',
'rj': 'Ajmer and a few areas along the border joined on 1 November 1956.',
'sk': '=In 1950 Sikkim was a kingdom of its own. It has been a state of India since 16 May 1975.',
'tn': 'Andhra left the old Madras in 1953, Malabar and South Canara in 1956, when Kanyakumari joined. Tiruttani came back from Andhra Pradesh in 1960. The state has been called Tamil Nadu since 1969.',
'ts': 'All of it was in Andhra Pradesh from 1956. A state since 2 June 2014.',
'tr': 'A union territory from 1956, a full state since 21 January 1972.',
'up': 'Uttarakhand became a state of its own on 9 November 2000.',
'uk': 'A state since 9 November 2000, called Uttaranchal until 2007.',
'wb': 'Chandannagar joined in 1954, and Purulia and Islampur came from Bihar in 1956.'}
BORN={'AN':'1 October 1953','AP':'1 November 1956','KL':'1 November 1956','GJ':'1 May 1960','MH':'1 May 1960','NL':'1 December 1963','HR':'1 November 1966','CH':'1 November 1966','ML':'21 January 1972','MZ':'21 January 1972','AR':'21 January 1972','SK':'16 May 1975','CG':'1 November 2000','UK':'9 November 2000','JH':'15 November 2000','TS':'2 June 2014','LA':'31 October 2019','LK':'1 November 1956','GA':'December 1961'}
SIDE={'PT':-1,'GA':-1,'DD':-1,'DN':-1,'FR':1,'PY':1,'LK':-1,'AI':-1,'TC':-1,'CO':-1,'TR':-1,'MN':1,'MZ':1,'NL':1}
for q in Q['L']['BO']:
    if q[0]==0:q+=[212,650]
ents=sorted(Q['col'],key=lambda e:e);ix={e:i for i,e in enumerate(ents)}
norm=lambda x,d:[[0,d]] if x is None else [[0,x]] if isinstance(x,str) else x
P=collections.OrderedDict();S={}
def key(i):
    a=i.split('-');return a[0],int(a[-1])
for i in sorted(V,key=key):
    v=tuple(ix[e] for e in V[i]);k=P.setdefault(v,len(P));s=i.split('-')[0];S.setdefault(s,[])
    if S[s] and S[s][-1][0]==k and '-ls-' not in i:S[s][-1][1]+=1
    else:S[s].append([k,1])
# seats in order of their number; runs of [path, how many]
seq={}
for i in sorted(V,key=key):seq.setdefault(i.split('-')[0],[]).append(key(i)[1])
bad={s:q for s,q in seq.items() if q!=list(range(1,len(q)+1))}
print('not numbered 1..n:',{s:len(q) for s,q in bad.items()})
assert set(NOTE)==set(S);D={'n':NOTE,'c0':ents,'y':[int(y) if y!='now' else None for y in STOP],'t':T,'w':W,'e':[[norm(Q['NAME'][e],''),norm(Q['KIND'].get(e),'s'),Q['col'][e],Q['L'][e],SIDE.get(e,0)] for e in ents],'p':[list(v) for v in P],'s':{s:[x for r in l for x in r] for s,l in S.items()},'c':[h[0] for h in Q['hue']],'d':[h[1] for h in Q['hue']]}
import sys;sys.argv=['x',B];sys.path.insert(0,B);import pk
pk.save(SITE+'data/states.json',D);assert pk.load(SITE+'data/states.json')==json.loads(json.dumps(D));print(os.path.getsize(SITE+'data/states.json'),len(P))
