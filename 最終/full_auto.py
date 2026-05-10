ws = get_world_size()
rws = range(ws)

left_of = {
	North: West,
	East: North,
	South: East,
	West: South
}

right_of = {
	North: East,
	East: South,
	South: West,
	West: North
}

back_of = {
	North: South,
	East: West,
	South: North,
	West: East
}

maze_dir = North
gold_goal = 0
maze_cost = 0

dino_route = [
	East,
	North,
	North,
	East,
	South,
	South,
	East,
	North,
	North,
	North,
	West,
	West,
	West,
	South,
	South,
	South
]


def update_world():
	global ws
	global rws

	ws = get_world_size()
	rws = range(ws)


def two_digits(n):
	s = str(n)
	if len(s) < 2:
		return "0" + s
	return s


def show_time(start_time):
	t = get_time() - start_time

	d = t // 86400
	t = t - d * 86400

	h = t // 3600
	t = t - h * 3600

	m = t // 60
	t = t - m * 60

	s = t // 1

	quick_print("Done: " + str(d) + "d " + two_digits(h) + "h " + two_digits(m) + "m " + two_digits(s) + "s")


def ground_for(entity):
	if entity == Entities.Grass:
		return Grounds.Grassland
	if entity == Entities.Bush:
		return Grounds.Grassland

	return Grounds.Soil


def prepare_ground(entity):
	target = ground_for(entity)

	if get_ground_type() != target:
		till()


def safe_plant(entity):
	if get_entity_type() != entity:
		plant(entity)


def water_if_possible():
	if num_unlocked(Unlocks.Watering) == 0:
		return

	if get_ground_type() != Grounds.Soil:
		return

	while get_water() < 0.45 and num_items(Items.Water) > 0:
		use_item(Items.Water)


def harvest_tile():
	if can_harvest():
		harvest()


def plant_tile(entity, use_water):
	if can_harvest():
		harvest()
	elif get_entity_type() != entity:
		harvest()

	prepare_ground(entity)

	if use_water:
		water_if_possible()

	if get_entity_type() != entity:
		plant(entity)


def farm_grass():
	for x in rws:
		for y in rws:
			if can_harvest():
				harvest()

			if num_unlocked(Unlocks.Plant) > 0:
				if get_ground_type() != Grounds.Grassland:
					till()

				if get_entity_type() != Entities.Grass:
					plant(Entities.Grass)

			move(East)
		move(North)


def farm_bushes():
	if can_harvest():
		harvest()

	if num_unlocked(Unlocks.Plant) > 0:
		if get_ground_type() != Grounds.Grassland:
			till()

		if get_entity_type() != Entities.Bush:
			plant(Entities.Bush)


def farm_trees():
	for x in rws:
		for y in rws:
			if (get_pos_x() + get_pos_y()) % 2 == 0:
				plant_tile(Entities.Tree, True)
			else:
				harvest_tile()

			move(East)
		move(North)


def wait_until_ready():
	while not can_harvest() and get_entity_type() != None and get_entity_type() != Entities.Dead_Pumpkin:
		pass


def required_amount(base):
	if base < ws * ws:
		return ws * ws
	return base


def get_resources_for(entity, count):
	wait_until_ready()

	count = required_amount(count)
	cost = get_cost(entity)

	for item in cost:
		need = cost[item] * count
		if num_items(item) < need:
			farm_item(item, need)


def farm_carrots(target):
	level = num_unlocked(Unlocks.Carrots)
	if level < 1:
		level = 1

	get_resources_for(Entities.Carrot, target // (2 ** (level - 1)) + ws)

	for x in rws:
		for y in rws:
			plant_tile(Entities.Carrot, True)
			move(East)
		move(North)


def farm_pumpkins(target):
	level = num_unlocked(Unlocks.Pumpkins)
	if level < 1:
		level = 1

	get_resources_for(Entities.Pumpkin, target // (2 * (2 ** (level - 1))) + ws)

	for x in rws:
		for y in rws:
			plant_tile(Entities.Pumpkin, True)

			if num_unlocked(Unlocks.Fertilizer) > 0:
				if num_items(Items.Fertilizer) > 0:
					use_item(Items.Fertilizer)

			move(East)
		move(North)


def farm_cactus(target):
	level = num_unlocked(Unlocks.Cactus)
	if level < 1:
		level = 1

	get_resources_for(Entities.Cactus, target // (2 ** (level - 1)) + ws)

	for x in rws:
		for y in rws:
			plant_tile(Entities.Cactus, True)
			move(East)
		move(North)


def farm_bones_once():
	get_resources_for(Entities.Apple, ws * ws)

	clear()
	change_hat(Hats.Dinosaur_Hat)

	alive = True

	while alive:
		for d in dino_route:
			if not move(d):
				alive = False
				break

	change_hat(Hats.Straw_Hat)


def make_maze():
	global maze_cost

	clear()

	maze_cost = get_world_size() * (2 ** (num_unlocked(Unlocks.Mazes) - 1))

	if num_items(Items.Weird_Substance) < maze_cost:
		return False

	if get_ground_type() != Grounds.Grassland:
		till()

	plant(Entities.Bush)
	use_item(Items.Weird_Substance, maze_cost)

	return True


def search_maze():
	global maze_dir
	global gold_goal

	while num_items(Items.Gold) < gold_goal and num_items(Items.Weird_Substance) >= maze_cost:
		while get_entity_type() == Entities.Hedge:
			if move(right_of[maze_dir]):
				maze_dir = right_of[maze_dir]
			elif move(maze_dir):
				pass
			elif move(left_of[maze_dir]):
				maze_dir = left_of[maze_dir]
			else:
				maze_dir = back_of[maze_dir]
				move(maze_dir)

		if get_entity_type() == Entities.Treasure:
			harvest()
			make_maze()
			maze_dir = North
		else:
			break


def farm_gold(target):
	global gold_goal
	global maze_dir

	gold_goal = target

	while num_items(Items.Gold) < gold_goal:
		if num_items(Items.Weird_Substance) < get_world_size() * (2 ** (num_unlocked(Unlocks.Mazes) - 1)):
			farm_item(Items.Weird_Substance, num_items(Items.Weird_Substance) + ws * ws)

		maze_dir = North

		if make_maze():
			search_maze()
		else:
			farm_item(Items.Weird_Substance, num_items(Items.Weird_Substance) + ws * ws)


def farm_item(item, target):
	while num_items(item) < target:
		if item == Items.Hay:
			farm_grass()

		elif item == Items.Wood:
			if num_unlocked(Unlocks.Trees) > 0:
				farm_trees()
			else:
				farm_bushes()

		elif item == Items.Carrot:
			farm_carrots(target - num_items(item))

		elif item == Items.Pumpkin:
			farm_pumpkins(target - num_items(item))

		elif item == Items.Weird_Substance:
			if num_unlocked(Unlocks.Pumpkins) == 0:
				farm_item(Items.Pumpkin, 1)
			else:
				farm_pumpkins(target - num_items(item))

		elif item == Items.Cactus:
			farm_cactus(target - num_items(item))

		elif item == Items.Bone:
			farm_bones_once()

		elif item == Items.Gold:
			farm_gold(target)

		else:
			farm_grass()


def unlock_safely(tech):
	cost = get_cost(tech)

	for item in cost:
		if num_items(item) < cost[item]:
			farm_item(item, cost[item])

	if not unlock(tech):
		unlock_safely(tech)

	if tech == Unlocks.Expand:
		update_world()


def full_auto():
	start = get_time()

	quick_print("Full Automation start")

	unlock_safely(Unlocks.Speed)
	unlock_safely(Unlocks.Plant)
	unlock_safely(Unlocks.Carrots)

	unlock_safely(Unlocks.Speed)
	unlock_safely(Unlocks.Watering)
	unlock_safely(Unlocks.Trees)

	unlock_safely(Unlocks.Speed)
	unlock_safely(Unlocks.Expand)
	unlock_safely(Unlocks.Expand)

	unlock_safely(Unlocks.Speed)
	unlock_safely(Unlocks.Fertilizer)
	unlock_safely(Unlocks.Pumpkins)

	unlock_safely(Unlocks.Expand)
	unlock_safely(Unlocks.Fertilizer)
	unlock_safely(Unlocks.Fertilizer)

	unlock_safely(Unlocks.Grass)
	unlock_safely(Unlocks.Trees)
	unlock_safely(Unlocks.Carrots)

	unlock_safely(Unlocks.Speed)
	unlock_safely(Unlocks.Watering)
	unlock_safely(Unlocks.Fertilizer)

	unlock_safely(Unlocks.Grass)
	unlock_safely(Unlocks.Trees)
	unlock_safely(Unlocks.Carrots)
	unlock_safely(Unlocks.Pumpkins)

	unlock_safely(Unlocks.Watering)

	unlock_safely(Unlocks.Cactus)
	unlock_safely(Unlocks.Cactus)

	unlock_safely(Unlocks.Dinosaurs)
	unlock_safely(Unlocks.Dinosaurs)

	unlock_safely(Unlocks.Mazes)
	unlock_safely(Unlocks.Leaderboard)

	do_a_flip()
	pet_the_piggy()

	show_time(start)


if num_unlocked(Unlocks.Speed) == 0 and num_unlocked(Unlocks.Plant) == 0:
	full_auto()
else:
	print("このコードは leaderboard_run から呼び出してください")
	print('leaderboard_run(Leaderboards.Fastest_Reset, "full_auto", 1000)')