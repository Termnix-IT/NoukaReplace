import u, m

amount = get_world_size() * 2**(num_unlocked(Unlocks.Mazes) - 1)

prev_count = 0

def treasure(id):
	global prev_count
	
	old_id = id
	
	if id >= 25:
		id -= 25

	x = id % 5
	y = id // 5
	m.moveto(x, y)
	for i in range(2):
		do_a_flip()
		
	if old_id == 31:
		plant(Entities.Bush)
		plant(Entities.Bush)
		use_item(Items.Weird_Substance, amount)
	
	while True:
		if get_entity_type() == Entities.Treasure:
			curr_count = get_tick_count()
			if curr_count - prev_count > 10000:
				harvest()
				plant(Entities.Bush)
				use_item(Items.Weird_Substance, amount)
				prev_count = curr_count
			else:
				use_item(Items.Weird_Substance, amount)
	
def do_treasure(id):
	def f():
		treasure(id)
	return f

set_world_size(5)

for i in range(31):
	spawn_drone(do_treasure(i))

do_treasure(31)()
