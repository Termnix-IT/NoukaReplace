NEXT = {
	North: (0, 1),
	South: (0, -1),
	East: (1, 0),
	West: (-1, 0),
}

def pos():
	return (get_pos_x(), get_pos_y())

def moveto(x, y):
	last_dir = None
	cx = get_pos_x()
	cy = get_pos_y()
	dx = x - cx
	dy = y - cy
	if dx < 0:
		for i in range(-dx):
			move(West)
			last_dir = West
	if dx > 0:
		for i in range(dx):
			move(East)
			last_dir = East
	if dy < 0:
		for j in range(-dy):
			move(South)
			last_dir = South
	if dy > 0:
		for j in range(dy):
			move(North)
			last_dir = North
	return last_dir

def next(dir):
	cx, cy = pos()
	dx, dy = NEXT[dir]
	return (cx + dx, cy + dy)