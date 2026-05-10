# =========================
# 競争事業用：Hay リーダーボード
# Leaderboards.Hay 用
# =========================

TARGET_HAY = 2000000000

world_size = get_world_size()

companion_mapping = {}
hay_mapping = {}


def set_grassland():
	if get_ground_type() != Grounds.Grassland:
		till()


def plant_companion(entity):
	if entity == Entities.Carrot:
		if get_ground_type() != Grounds.Soil:
			till()
		plant(Entities.Carrot)

	elif entity == Entities.Grass:
		set_grassland()

	else:
		set_grassland()
		plant(entity)


def track_companion(curr_x, curr_y):
	result = get_companion()

	if result == None:
		return

	target_entity, target_pos = result
	target_x, target_y = target_pos

	if (target_x, target_y) not in companion_mapping:
		companion_mapping[(target_x, target_y)] = target_entity
		hay_mapping[(curr_x, curr_y)] = (target_x, target_y)


def clear_old_companion(curr_x, curr_y):
	if (curr_x, curr_y) in hay_mapping:
		companion_pos = hay_mapping[(curr_x, curr_y)]
		hay_mapping.pop((curr_x, curr_y))

		if companion_pos in companion_mapping:
			companion_mapping.pop(companion_pos)


def hay_worker():
	while num_items(Items.Hay) < TARGET_HAY:
		curr_x = get_pos_x()
		curr_y = get_pos_y()

		if get_entity_type() == Entities.Grass:
			harvest()

			clear_old_companion(curr_x, curr_y)

			if (curr_x, curr_y) in companion_mapping:
				target_entity = companion_mapping[(curr_x, curr_y)]
				plant_companion(target_entity)
			else:
				track_companion(curr_x, curr_y)

		else:
			if (curr_x, curr_y) not in companion_mapping:
				if can_harvest():
					harvest()

				set_grassland()
				track_companion(curr_x, curr_y)

		move(North)


for i in range(world_size - 1):
	while num_drones() >= max_drones():
		pass

	spawn_drone(hay_worker)
	move(East)


hay_worker()