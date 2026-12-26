# one party, several codes in the source
FAM={'INC(I)':'INC','ADK':'ADMK','FBL':'AIFB','MUL':'IUML','JP':'JNP','NPEP':'NPP','MRP':'MPP','PWPI':'PWP','PDP':'JKPDP','MZPC':'PPC','ICS(SCS)':'IC(S)','ADS':'ADAL','MIM':'AIMIM','AUDF':'AIUDF','HSPDP':'HPD'}
PLACE={'PDP':{'jk'},'JP':None}
def fam(p,y,s=''):
    if p=='BLD' and y==1977:return 'JNP'
    if p=='PDP' and s and s!='jk':return p
    if p=='PC' and s=='mz':return 'PPC'
    if p=='IND' and y==1987 and s=='mz':return 'MNF'      # the front was not yet a recognised party; all 24 are its seats
    return FAM.get(p,p)
