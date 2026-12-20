T=1.06; LEAD=0.15
# sentence (beat) start times in each take; last two = CTA start, speech end
S={
'01_door_stuck':[0.16,4.0,5.8,7.6,9.65,13.36,14.75,16.16,20.88],
'02_headrest_myth':[0.16,3.28,6.24,11.84,15.64,17.2,19.0,21.12,24.56,27.04],
'03_parents':[0.08,5.68,10.4,13.12,15.76,17.72,19.36,23.04,25.44,27.52],
'04_gift':[0.08,4.48,8.64,12.36,16.28,19.88,23.76,26.32],
'05_young_fast':[0.08,3.2,8.92,12.52,13.96,16.96,19.04],
'06_three_things':[0.08,5.76,8.32,10.92,15.84,20.56,22.88,25.36],
'07_veteran':[0.16,2.96,9.12,13.2,16.96,19.84,22.56],
'08_offer':[0.08,4.96,10.4,13.44,16.76,20.6,24.88,26.88],
'09_glass_test':[0.16,2.384,4.773,8.56,10.24,12.48,14.24,16.512,19.2],
'12_why_every_car':[0.16,3.68,8.44,11.04,13.76,16.72,19.44,22.16,24.0,26.56],
}
def plan(n):
    s=S[n]; s0=s[0]
    vt=[LEAD+(x-s0)/T for x in s]   # video times of sentence starts
    cut=[0]+[v-0.08 for v in vt[1:-1]]  # beat boundaries (slightly before word)
    beats=[cut[i+1]-cut[i] for i in range(len(cut)-1)]
    endd=max(3.2,(vt[-1]-vt[-2])+1.3)
    return beats,endd,cut[-1]
if __name__=='__main__':
    for n in S:
        b,e,c=plan(n); print(n,[round(x,2) for x in b],'end',round(e,2),'total',round(c+e,2))
