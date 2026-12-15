"""GamePilot Relay 01. Python 3.9+, standard library only."""
import json
import time
from pathlib import Path
from datetime import datetime, timezone
import tkinter as tk
from tkinter import ttk

V = [(0,-1),(1,0),(0,1),(-1,0)]
HEADINGS = ['NORTH','EAST','SOUTH','WEST']

def maze(seed,n):
    grid = [[0]*4 for _ in range(n*n)]
    stack,seen,depth,goal = [0],{0},0,0
    while stack:
        a=stack[-1]
        options=[]
        for j,(dx,dy) in enumerate(V):
            x,y=a%n+dx,a//n+dy
            b=y*n+x
            if 0<=x<n and 0<=y<n and b not in seen:
                options.append((j,b))
        if not options:
            stack.pop()
            continue
        seed=(1664525*seed+1013904223) % (2**32)
        j,b=options[seed*len(options)//2**32]
        grid[a][j]=grid[b][(j+2)%4]=1
        seen.add(b)
        stack.append(b)
        if len(stack)>depth:
            depth,goal=len(stack),b
    return grid,goal

class Relay:
    def __init__(self,root):
        self.root=root
        root.title('GamePilot | Relay 01')
        root.resizable(False,False)
        self.canvas=tk.Canvas(root,width=760,height=494,bg='#0b111b',highlightthickness=0)
        self.canvas.pack()
        self.c=self.canvas
        controls=tk.Frame(root,bg='#101c26')
        controls.pack(fill='x')
        def choice(values,width):
            w=ttk.Combobox(controls,values=values,width=width,state='readonly')
            w.current(0)
            w.pack(side='left',padx=8,pady=10)
            return w
        tk.Label(controls,text=' SEED',bg='#101c26',fg='white').pack(side='left')
        self.seed=choice([273,274,275,276,277,278,279,280],7)
        self.size=choice([3,5,8],4)
        self.mode=choice(['Agent','Human'],9)
        for label,fn in [('Start / Reset',self.start),('Left',lambda:self.act(-3,'clickLeft')),('Right',lambda:self.act(3,'clickRight'))]:
            ttk.Button(controls,text=label,command=fn).pack(side='left',padx=6)
        self.live=False
        self.run=None
        self.drag=None
        self.c.bind('<ButtonPress-1>',self.down)
        self.c.bind('<ButtonRelease-1>',self.up)
        root.bind('<KeyPress>',self.press)
        root.protocol('WM_DELETE_WINDOW',self.close)
        self.draw()
    def down(self,e):
        self.drag=e.x
        self.c.focus_set()
    def up(self,e):
        if self.drag is not None and abs(e.x-self.drag)>30:
            self.act(3 if e.x>self.drag else -3,'dragRight' if e.x>self.drag else 'dragLeft')
        self.drag=None
    def press(self,e):
        if e.widget!=self.c:return
        k=e.keysym.lower()
        j={'w':0,'a':-1,'s':2,'d':1,'left':-3,'right':3}.get(k)
        if j is not None:self.act(j,k)
    def finish(self,reason):
        if self.live:
            self.run.update(result=reason,duration_ms=self.elapsed())
            self.live=False
            self.save()
    def close(self):
        self.finish('closed')
        self.root.destroy()
    def elapsed(self):
        return round((time.perf_counter()-self.t)*1000)
    def start(self):
        self.finish('reset')
        self.n=int(self.size.get())
        seed=int(self.seed.get())
        self.grid,self.exit=maze(seed,self.n)
        self.a=0
        self.d=self.grid[0].index(1)
        self.live=True
        stamp=datetime.now(timezone.utc)
        self.out=Path(__file__).with_name(stamp.strftime('relay-%Y%m%d-%H%M%S-%f.json'))
        self.run=dict(version='0.1.0-native',started=stamp.isoformat(),seed=seed,n=self.n,pilot=self.mode.get(),initial=self.pose(),exit=[self.exit%self.n,self.exit//self.n],events=[],blocks=0,result='incomplete')
        self.c.focus_set()
        self.t=time.perf_counter()
        self.draw('Find the mint EXIT')
        self.save()
    def save(self):
        try:
            tmp=self.out.with_suffix('.tmp')
            tmp.write_text(json.dumps(self.run,indent=2),encoding='utf8')
            tmp.replace(self.out)
        except OSError:
            self.label(380,460,'Log write failed. Check folder access.',12,'orange')
    def pose(self):
        return [self.a%self.n,self.a//self.n,self.d]
    def act(self,j,source):
        if not self.live:return
        self.c.focus_set()
        t=time.perf_counter()
        e=dict(source=source,at_ms=self.elapsed(),before=self.pose())
        h=(self.d+j)%4
        if abs(j)==3:
            self.d=(self.d+(1 if j>0 else -1))%4
            result='turn'
        elif self.grid[self.a][h]:
            dx,dy=V[h]
            self.a+=dx+dy*self.n
            result='step'
        else:
            self.run['blocks']+=1
            result='blocked'
        e.update(result=result,after=self.pose())
        self.run['events'].append(e)
        if self.a==self.exit:
            self.live=False
            self.run.update(result='success',duration_ms=e['at_ms'])
        self.draw(source+' / '+result.upper())
        e['draw_submit_ms']=round(1000*(time.perf_counter()-t),3)
        self.save()
    def label(self,x,y,s,size=12,color='#dcf2fc'):
        self.c.create_text(x,y,text=s,fill=color,font=('Consolas',size,'bold'))
    def box(self,x,y,X,Y,col):
        self.c.create_rectangle(x,y,X,Y,fill=col,outline='')
    def draw(self,msg=''):
        self.c.delete('all')
        mint='#77ffda'
        if self.live:
            cells=[self.a]
            u,v=V[self.d]
            while self.grid[cells[-1]][self.d]:
                cells.append(cells[-1]+u+v*self.n)
            self.box(0,240,760,444,'#32495e')
            for k in reversed(range(len(cells))):
                i=cells[k]
                r=280/(2*k+1)
                R=280/max(.15,2*k-1)
                if k==len(cells)-1:
                    self.box(380-r,240-r,380+r,240+r,'#2c4154')
                    for j in range(-2,3):
                        self.box(380+j*r*.43,240-r,382+j*r*.43,240+r,'#1d3040')
                    self.box(380-r,222,380+r,258,'#192736')
                    self.label(380,240,'/ / / / /',max(6,int(r*.09)),'#ffb366')
                for side in [-1,1]:
                    opened=self.grid[i][(self.d+side)%4]
                    def band(a,b,col):
                        self.c.create_polygon(380+side*r,240+r*a,380+side*R,240+R*a,380+side*R,240+R*b,380+side*r,240+r*b,fill=col)
                    band(-1,1,'#0a1720' if opened else '#344e63')
                    if not opened:
                        band(.19,.27,'#16293b')
                        band(.21,.22,'#ecaa61')
                        for l in range(1,5):
                            z=280/max(.15,2*k+1-.4*l)
                            self.box(380+side*z,240-z,382+side*z,240+z,'#192d40')
                    else:
                        band(.45,1,'#24384b')
                    band(.88,.91,mint if opened else '#98b6ca')
                    self.box(380+side*r,240-r,385+side*r,240+r,mint if opened else '#16293b')
                    for s in [1,-1]:
                        self.c.create_line(380+.6*side*r,240+s*r,380+.6*side*R,240+s*R,fill='#7698ac',width=2)
                self.box(380-r,240+r,380+r,242+r,'#172c40')
                self.box(380-r*.5,240-r,380+r*.5,244-r,'#d9ffff')
                if i==self.exit and k:
                    z=140/k
                    self.box(380-z*.6,240-z*.75,380+z*.6,240+z,mint)
                    self.box(384-z*.6,244-z*.75,376+z*.6,240+z,'#13665e')
                    self.label(380,240,'EXIT',max(7,int(z*.23)),mint)
            for j in [-1,0,1]:
                X=380+60*j
                self.box(X-25,372,X+25,411,'#091722')
                ok=self.grid[self.a][(self.d+j)%4]
                self.label(X,390,['←','↑','→'][j+1] if ok else '×',20,mint if ok else '#ffaf68')
            self.label(380,240,'+',14)
        else:
            self.label(380,194,'RELAY COMPLETE' if self.run else 'RELAY  /  01',30,mint)
            self.label(380,252,('%.3f s  ·  JSON recorded'%(self.run['duration_ms']/1000)) if self.run else 'Choose a pilot and press Start / Reset')
        self.box(0,0,760,58,'#0b111b')
        self.box(0,426,760,494,'#0b111b')
        self.label(95,29,'◈ GamePilot',16,mint)
        if self.run:
            r=self.run
            self.label(365,29,f"{r['pilot']}  /  {r['seed']}  /  {self.n}×{self.n}  /  {HEADINGS[self.d]}",11)
            self.label(630,29,f"{len(r['events'])} inputs · {r['blocks']} blocked",11)
        self.label(380,445,msg or 'Mint arrows show open paths. Orange crosses mark walls.',12,mint)
        self.label(380,475,'WASD move   /   arrows or drag to turn   /   reach EXIT',11,'#99b6c9')

if __name__=='__main__':
    root=tk.Tk()
    Relay(root)
    root.mainloop()

