# bank accounts by state (Jan Dhan, 2026) and people of 2011
import json,re,sys
sys.path.insert(0,'.')
P='./site/';M=json.load(open(P+'data/india.json'))
j=json.load(open('out/pmjdy.json'));R=j['R']
N={'Andaman And Nicobar Islands':'an','Andhra Pradesh':'ap','Arunachal Pradesh':'ar','Assam':'as','Bihar':'br','Chandigarh':'ch','Chhattisgarh':'cg','Delhi':'dl','Goa':'ga','Gujarat':'gj','Haryana':'hr','Himachal Pradesh':'hp','Jammu And Kashmir':'jk','Jharkhand':'jh','Karnataka':'ka','Kerala':'kl','Ladakh':'la','Lakshadweep':'ld','Madhya Pradesh':'mp','Maharashtra':'mh','Manipur':'mn','Meghalaya':'ml','Mizoram':'mz','Nagaland':'nl','Odisha':'od','Puducherry':'py','Punjab':'pb','Rajasthan':'rj','Sikkim':'sk','Tamil Nadu':'tn','Telangana':'ts','The Dadra And Nagar Haveli And Daman And Diu':'dn','Tripura':'tr','Uttar Pradesh':'up','Uttarakhand':'uk','West Bengal':'wb'}
out={N[k]:v[2] for k,v in R.items() if k in N};assert len(out)==36,len(out);tot=R['Total'][2];assert sum(out.values())==tot,(sum(out.values()),tot)
json.dump(out,open('out/jd.json','w'));print(tot)
