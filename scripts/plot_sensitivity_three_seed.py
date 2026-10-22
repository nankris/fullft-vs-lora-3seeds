"""Display registered math results alongside the distinct scoring sensitivity."""
import pathlib,json
import matplotlib;matplotlib.use('Agg')
import matplotlib.pyplot as plt
R=pathlib.Path(__file__).resolve().parents[1];O=R/'results'
s=json.loads((O/'summary.json').read_text());t=json.loads((O/'truncation_sensitivity.json').read_text())
plt.rcParams.update({'font.size':12,'savefig.dpi':150,'axes.spines.top':False,'axes.spines.right':False})
fig,ax=plt.subplots(figsize=(10,5.3))
data=[('All 500 items: primary',s['H1'],'#234f70'),('Common valid-format items',s['H2'],'#3b8975'),('All 500: capped = wrong\n(post-hoc sensitivity)',t['extra_full_loss'],'#c36a38')]
for y,(label,st,color) in zip([2,1,0],data):
 v=st['estimate'];lo,hi=st['ci'];ax.errorbar(v,y,xerr=[[v-lo],[hi-v]],fmt='o',markersize=8,capsize=5,color=color)
 ax.text(v,y+.18,f'{v:+.2f} [{lo:+.2f}, {hi:+.2f}]',ha='center',fontsize=11,bbox={'facecolor':'white','edgecolor':'none','pad':2})
ax.axvline(0,color='gray',linestyle=':',label='No difference')
ax.axvline(s['margin_pp'],color='black',linestyle='--',label=f"Registered margin: {s['margin_pp']:g} pp")
ax.set(yticks=[2,1,0],yticklabels=[x[0] for x in data],ylim=(-.8,2.6),xlabel='Extra math loss from full FT (percentage points)')
ax.legend(loc='lower right',fontsize=9)
fig.suptitle('Math retention depends on the scoring contract',fontsize=15)
ax.set_title('Three complete paired seeds; 95% paired seed/item bootstrap intervals',fontsize=11,pad=8)
fig.tight_layout();fig.savefig(R/'figures/forgetting_gap.png');plt.close(fig)
