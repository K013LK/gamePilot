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

