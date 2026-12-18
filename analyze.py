import pandas as pd
import numpy as np
from pathlib import Path
from scipy import stats
p=Path(__file__).resolve().parent
(p.parent/'output').mkdir(exist_ok=True)
pop=pd.read_csv(p/'population.csv')
workbook=next((p.parent/'input').rglob('*.xlsx'))
alloc=pd.read_excel(workbook)
alloc.columns=['SourceName','Funding_Billions']
alloc['State']=alloc.SourceName.str.strip().str.title().replace({'Deleware':'Delaware','District Of Columbia':'District of Columbia','Us Virgin Islands':'U.S. Virgin Islands','Northern Mariana Islands':'Northern Mariana Islands'})
states=pop.merge(alloc[['State','Funding_Billions']],on='State',how='left',validate='one_to_one')
assert len(states)==51 and states.Funding_Billions.notna().all()
assert states.Population_2022.sum()==333287557
states['Funding_Dollars']=states.Funding_Billions*1e9
states['Funding_Per_Resident']=states.Funding_Dollars/states.Population_2022
benchmark=states.Funding_Dollars.sum()/states.Population_2022.sum()
states['Benchmark_Per_Resident']=benchmark
states['Difference_From_Benchmark']=states.Funding_Per_Resident-benchmark
states['Population_Quartile']=pd.qcut(states.Population_2022,4,labels=['Smallest','Lower middle','Upper middle','Largest'])
states['Region_Type']='State or DC'
states['Population_Year']=2022
territories=pd.DataFrame([
 ('American Samoa','AS',49710,2020),('Guam','GU',153836,2020),
 ('Northern Mariana Islands','MP',47329,2020),('Puerto Rico','PR',3221789,2022),('U.S. Virgin Islands','VI',87146,2020)],columns=['State','Abbreviation','Population_2022','Population_Year'])
territories=territories.merge(alloc[['State','Funding_Billions']],on='State',how='left',validate='one_to_one')
assert territories.Funding_Billions.notna().all()
territories['Funding_Dollars']=territories.Funding_Billions*1e9
territories['Funding_Per_Resident']=territories.Funding_Dollars/territories.Population_2022
territories['Region_Type']='Territory'
tribal=alloc[alloc['State']=='Tribal Communities'].copy()
assert len(tribal)==1 and len(alloc)==57
tribal['Region_Type']='Tribal aggregate'
tribal['Funding_Dollars']=tribal.Funding_Billions*1e9
cols=['State','Abbreviation','Region_Type','Population_2022','Population_Year','Funding_Billions','Funding_Dollars','Funding_Per_Resident','Winner_2020','Population_Quartile','Benchmark_Per_Resident','Difference_From_Benchmark']
all_data=pd.concat([states,territories,tribal],ignore_index=True).reindex(columns=cols).rename(columns={'Population_2022':'Population'})
all_data['Population']=all_data['Population'].astype('Int64')
all_data['Population_Year']=all_data['Population_Year'].astype('Int64')
all_data.to_csv(p.parent/'output'/'Story7_IIJA_Analysis_Data.csv',index=False,float_format='%.6f')
g=states.groupby('Winner_2020').agg(n=('State','size'),population=('Population_2022','sum'),funding=('Funding_Billions','sum'),median=('Funding_Per_Resident','median'),minimum=('Funding_Per_Resident','min'),maximum=('Funding_Per_Resident','max'))
g['weighted']=g.funding*1e9/g.population
r=states.Population_2022.corr(states.Funding_Billions)
X=np.column_stack([np.ones(len(states)),states.Population_2022/1e6,(states.Winner_2020=='Biden').astype(int)])
y=states.Funding_Billions.to_numpy()
coef=np.linalg.lstsq(X,y,rcond=None)[0]
resid=y-X@coef
df=len(y)-X.shape[1]
se=np.sqrt(np.diag(np.linalg.inv(X.T@X))*np.dot(resid,resid)/df)
pvalues=2*stats.t.sf(np.abs(coef/se),df)
rsq=1-np.dot(resid,resid)/np.dot(y-y.mean(),y-y.mean())
print('STATE/DC:', len(states),states.Funding_Billions.sum(),states.Population_2022.sum(),benchmark,r)
print('GROUPS:',g.to_string())
print('REG:',coef,pvalues,rsq)
print('QUARTILES',states.groupby('Population_Quartile',observed=False).agg(n=('State','size'),min_population=('Population_2022','min'),max_population=('Population_2022','max'),median_per_resident=('Funding_Per_Resident','median')).to_string())
print('top bottom',states.sort_values('Funding_Per_Resident',ascending=False)[['State','Population_2022','Funding_Billions','Funding_Per_Resident','Winner_2020']].to_string(index=False))
print('territories',territories[['State','Population_2022','Funding_Billions','Funding_Per_Resident']].to_string(index=False))
print('all allocation',all_data.Funding_Billions.sum())
