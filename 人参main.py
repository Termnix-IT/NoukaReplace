import m
N = 32
W = 8
H = 4
L = 1
#set_world_size(N)
#set_execution_speed(1)

def make_pts(id):
	ox = id %  4
	oy = id // 4
	pts = []
	for i in range(L):
		pts.append((ox * W + i * 2 + 3, oy * H + 1))
	return pts

def make_cells():
	cells = []
	for j in range(H):
		for i in range(W):
			cells.append(None)
	return cells

def tills(id, pts):
	x0 = id % 4 * W
	y0 = id // 4 * H
	for j in range(H):
		for i in range(W):
			m.moveto(x0 + i, y0 + j)
			till()
	for pt in pts:
		m.moveto(pt[0], pt[1])
		plant(Entities.Carrot)

def plant_carrot(id, cells, pos0):
	x0 = id % 4 * W
	y0 = id // 4 * H
	m.moveto(pos0[0], pos0[1])
	ox = pos0[0]
	oy = pos0[1]
	# エリア内が出るのを待つ
	plant(Entities.Carrot)
	while True:
		ent, pos = get_companion()
		px = pos[0]
		py = pos[1]
		#if ox <= px and px <= ox+1 and oy-1 <= py and py <= oy+2:
		if ox-3 <= px and px <= ox+3 and oy-1 <= py and py <= oy+2:
			break
		till()
		till()
		plant(Entities.Carrot)
	use_item(Items.Water)
	use_item(Items.Fertilizer)
	# すでに植わっている場合、対処不要
	if cells[(py-y0) * W + (px-x0)] == ent:
		return True
	m.moveto(pos[0], pos[1])
	# 除去
	harvest()
	plant(ent)
	cells[(py-y0) * W + (px-x0)] = ent
	return False
	
def harvest_carrot(id, cells, pos0):
	m.moveto(pos0[0], pos0[1])
	while True:
		if can_harvest():
			break
	harvest()
	plant_carrot(id, cells, pos0)
	return True

def proc(id):
	def f():
		cells = make_cells()
		pts = make_pts(id)
		tills(id, pts)
		for pt in pts:
			plant_carrot(id, cells, pt)
		idx = 0
		while True:
			harvest_carrot(id, cells, pts[idx])
			idx = (idx + 1) % len(pts)
	return f
				
clear()
for id in range(N):
	spawn_drone(proc(id))
proc(N-1)()