# ============================================================
# The Farmer Was Replaced
# Perfect Endgame main.py
#
# 対応モード：
# - auto_endgame     : 所持数を見て起動モードを自動選択
# - mega_mapped      : 終盤汎用メガファーム
# - mega_pumpkin     : かぼちゃ特化
# - mega_carrot      : にんじん特化
# - mega_sunflower   : ひまわり特化
# - mega_hay         : 草特化
# - mega_wood        : 木材特化
# - mega_resource    : 草 + 木材
# - cactus           : サボテン専用
# - maze             : 迷路専用
# - dino             : 恐竜専用
# - mixed            : 単体ドローン通常農業
# - sunflower        : 単体ドローンひまわり
# ============================================================


# ============================================================
# モード設定
# ============================================================

RUN_MODE = "mega_carrot"

# 畑の状態が崩れている時だけ True にして1回実行
RESET_FIELD_ON_START = True

USE_FERTILIZER = True


# ============================================================
# 水・肥料設定
# ============================================================

WATER_LIMIT = 0.55
HIGH_WATER_LIMIT = 0.75
CACTUS_WATER_LIMIT = 0.55


# ============================================================
# 自動モード用の目標値
# ============================================================

AUTO_BONE_TARGET = 5000
AUTO_CACTUS_TARGET = 20000
AUTO_CARROT_TARGET = 50000
AUTO_GOLD_TARGET = 10000
AUTO_POWER_TARGET = 3000
AUTO_WOOD_TARGET = 50000
AUTO_HAY_TARGET = 50000


# ============================================================
# 迷路・恐竜・サボテン設定
# ============================================================

MAZE_RELOCATE_COUNT = 3

DINO_MODE = "cycle"
DINO_MAX_ROUNDS = 999999

CACTUS_SORT_LIMIT_MULTIPLIER = 12


# ============================================================
# メガファーム設定
# ============================================================

DRONE_STRIDE = 1

# mega_resource の草比率
# 4なら 1/4列が草、3/4列が木材
RESOURCE_HAY_MOD = 4


# ============================================================
# 混植用
# ============================================================

companion_map = {}
base_to_companion = {}


# ============================================================
# 共通：位置・移動
# ============================================================

def current_pos():
	return (get_pos_x(), get_pos_y())


def shortest_delta(curr, dest):
	size = get_world_size()
	d = (dest - curr) % size

	if d > size / 2:
		d -= size

	return d


def move_to_x(x_target):
	d = shortest_delta(get_pos_x(), x_target)

	if d > 0:
		direction = East
	else:
		direction = West

	for i in range(abs(d)):
		move(direction)


def move_to_y(y_target):
	d = shortest_delta(get_pos_y(), y_target)

	if d > 0:
		direction = North
	else:
		direction = South

	for i in range(abs(d)):
		move(direction)


def move_to_pos(x_target, y_target):
	move_to_x(x_target)
	move_to_y(y_target)


def each_tile_by_column(func):
	size = get_world_size()
	move_to_pos(0, 0)

	for x in range(size):
		for y in range(size):
			func()

			if y < size - 1:
				move(North)

		if x < size - 1:
			move(East)
			move_to_y(0)


# ============================================================
# 共通：農業処理
# ============================================================

def water_if_needed(limit):
	if get_water() < limit:
		use_item(Items.Water)


def needs_soil(entity):
	return entity in [
		Entities.Carrot,
		Entities.Pumpkin,
		Entities.Sunflower,
		Entities.Cactus
	]


def ensure_ground_for(entity):
	if needs_soil(entity):
		if get_ground_type() != Grounds.Soil:
			till()
	else:
		if get_ground_type() != Grounds.Grassland:
			till()


def clear_dead_pumpkin():
	if get_entity_type() == Entities.Dead_Pumpkin:
		harvest()


def harvest_if_ready():
	if can_harvest():
		harvest()


def force_clear_tile():
	if get_entity_type() != None:
		harvest()


def force_plant(entity):
	ensure_ground_for(entity)

	current = get_entity_type()

	if current != None and current != entity:
		harvest()

	if get_entity_type() == None:
		plant(entity)


def fertilize_for(entity):
	if not USE_FERTILIZER:
		return

	if num_items(Items.Fertilizer) <= 0:
		return

	if can_harvest():
		return

	if entity in [
		Entities.Pumpkin,
		Entities.Carrot,
		Entities.Cactus,
		Entities.Sunflower
	]:
		use_item(Items.Fertilizer)


# ============================================================
# 単体ドローン：混植処理
# ============================================================

def remove_old_companion(base_pos):
	global companion_map
	global base_to_companion

	if base_pos in base_to_companion:
		old_companion_pos = base_to_companion[base_pos]

		if old_companion_pos in companion_map:
			companion_map.pop(old_companion_pos)

		base_to_companion.pop(base_pos)


def track_companion(base_pos):
	global companion_map
	global base_to_companion

	result = get_companion()

	if result == None:
		return

	target_entity, target_pos = result

	if target_pos not in companion_map:
		companion_map[target_pos] = target_entity
		base_to_companion[base_pos] = target_pos


def plant_entity(entity):
	ensure_ground_for(entity)

	if entity == Entities.Grass:
		return

	if get_entity_type() == None:
		plant(entity)


def work_companion_tile():
	pos = current_pos()
	target_entity = companion_map[pos]

	clear_dead_pumpkin()
	harvest_if_ready()
	plant_entity(target_entity)

	water_if_needed(WATER_LIMIT)
	fertilize_for(target_entity)


def work_poly_base(base_entity):
	pos = current_pos()

	clear_dead_pumpkin()

	if can_harvest():
		harvest()
		remove_old_companion(pos)

	plant_entity(base_entity)
	water_if_needed(WATER_LIMIT)
	fertilize_for(base_entity)

	if pos not in base_to_companion:
		track_companion(pos)


# ============================================================
# mixed：単体ドローン通常農業
# ============================================================

def work_pumpkin_tile():
	clear_dead_pumpkin()

	if can_harvest():
		harvest()

	ensure_ground_for(Entities.Pumpkin)

	if get_entity_type() == None:
		plant(Entities.Pumpkin)

	water_if_needed(WATER_LIMIT)
	fertilize_for(Entities.Pumpkin)


def work_mixed_tile():
	pos = current_pos()
	x = get_pos_x()
	y = get_pos_y()
	size = get_world_size()

	if pos in companion_map:
		work_companion_tile()
		return

	if x < size - 2:
		work_pumpkin_tile()

	elif x == size - 2:
		work_poly_base(Entities.Carrot)

	else:
		if y % 3 == 0:
			work_poly_base(Entities.Tree)
		elif y % 3 == 1:
			work_poly_base(Entities.Bush)
		else:
			work_poly_base(Entities.Grass)


def run_mixed():
	while True:
		each_tile_by_column(work_mixed_tile)


# ============================================================
# sunflower：単体ドローンひまわり
# ============================================================

best_petals = -1
best_x = 0
best_y = 0
sunflower_found = False


def sunflower_tile_scan():
	global best_petals
	global best_x
	global best_y
	global sunflower_found

	ensure_ground_for(Entities.Sunflower)

	if get_entity_type() == None:
		plant(Entities.Sunflower)

	water_if_needed(HIGH_WATER_LIMIT)
	fertilize_for(Entities.Sunflower)

	if can_harvest():
		petals = measure()

		if petals > best_petals:
			best_petals = petals
			best_x = get_pos_x()
			best_y = get_pos_y()
			sunflower_found = True


def sunflower_round():
	global best_petals
	global best_x
	global best_y
	global sunflower_found

	best_petals = -1
	best_x = 0
	best_y = 0
	sunflower_found = False

	each_tile_by_column(sunflower_tile_scan)

	if sunflower_found:
		move_to_pos(best_x, best_y)
		harvest()


def run_sunflower():
	while True:
		sunflower_round()


# ============================================================
# Mega Farm：共通処理
# ============================================================

def get_drone_slots():
	size = get_world_size()
	slots = max_drones()

	if slots > size:
		slots = size

	return slots


def start_mega_farm(worker_func):
	global DRONE_STRIDE

	if RESET_FIELD_ON_START:
		clear()

	move_to_pos(0, 0)

	DRONE_STRIDE = get_drone_slots()

	for i in range(DRONE_STRIDE - 1):
		if num_drones() < max_drones():
			spawn_drone(worker_func)

		move(East)

	worker_func()


def mega_column_loop(tile_func):
	start_x = get_pos_x()
	size = get_world_size()

	while True:
		x = start_x

		while x < size:
			move_to_pos(x, 0)

			for y in range(size):
				tile_func()

				if y < size - 1:
					move(North)

			x += DRONE_STRIDE


# ============================================================
# Mega Farm：作物別処理
# ============================================================

def mega_work_pumpkin():
	clear_dead_pumpkin()

	if can_harvest():
		harvest()

	ensure_ground_for(Entities.Pumpkin)

	if get_entity_type() == None:
		plant(Entities.Pumpkin)

	water_if_needed(WATER_LIMIT)
	fertilize_for(Entities.Pumpkin)


def mega_work_carrot():
	clear_dead_pumpkin()

	if get_ground_type() != Grounds.Soil:
		till()

	current = get_entity_type()

	if current != None and current != Entities.Carrot:
		harvest()

	if can_harvest():
		harvest()

	if get_entity_type() == None:
		plant(Entities.Carrot)

	water_if_needed(WATER_LIMIT)
	fertilize_for(Entities.Carrot)


def mega_work_sunflower():
	if can_harvest():
		harvest()

	ensure_ground_for(Entities.Sunflower)

	if get_entity_type() == None:
		plant(Entities.Sunflower)

	water_if_needed(HIGH_WATER_LIMIT)
	fertilize_for(Entities.Sunflower)


def mega_work_hay():
	if get_ground_type() != Grounds.Grassland:
		till()

	current = get_entity_type()

	if current != None and current != Entities.Grass:
		harvest()

	if can_harvest():
		harvest()


def mega_work_wood():
	x = get_pos_x()
	y = get_pos_y()

	# 木・低木はGrassland運用
	if get_ground_type() != Grounds.Grassland:
		till()

	# 木を隣接させないため、市松模様でTree/Bushを分ける
	if (x + y) % 2 == 0:
		target = Entities.Tree
	else:
		target = Entities.Bush

	# ここが重要：
	# None判定を使わず、毎回harvest → plantを試す
	# Grassland上の草が邪魔していても、harvestで整理しやすくする
	harvest()
	plant(target)

	water_if_needed(WATER_LIMIT)

	if get_ground_type() != Grounds.Grassland:
		till()

	target = Entities.Tree

	# 木の隣接を避けるため、市松模様でBushを混ぜる
	if (x + y) % 2 == 1:
		target = Entities.Bush

	current = get_entity_type()

	if current != None and current != target:
		harvest()

	if can_harvest():
		harvest()

	if get_entity_type() == None:
		plant(target)

	water_if_needed(WATER_LIMIT)


# ============================================================
# Mega Farm：列配分
# ============================================================

def mega_mapped_tile():
	size = get_world_size()
	x = get_pos_x()

	# 終盤汎用配分
	# 0〜49%   : かぼちゃ
	# 50〜64%  : にんじん
	# 65〜74%  : ひまわり
	# 75〜94%  : 木材
	# 95〜100% : 草
	p = x * 100 / size

	if p < 50:
		mega_work_pumpkin()

	elif p < 65:
		mega_work_carrot()

	elif p < 75:
		mega_work_sunflower()

	elif p < 95:
		mega_work_wood()

	else:
		mega_work_hay()


def mega_pumpkin_tile():
	mega_work_pumpkin()


def mega_carrot_tile():
	mega_work_carrot()


def mega_sunflower_tile():
	mega_work_sunflower()


def mega_hay_tile():
	mega_work_hay()


def mega_wood_tile():
	mega_work_wood()


def mega_resource_tile():
	x = get_pos_x()

	if x % RESOURCE_HAY_MOD == 0:
		mega_work_hay()
	else:
		mega_work_wood()


def mega_mapped_worker():
	mega_column_loop(mega_mapped_tile)


def mega_pumpkin_worker():
	mega_column_loop(mega_pumpkin_tile)


def mega_carrot_worker():
	mega_column_loop(mega_carrot_tile)


def mega_sunflower_worker():
	mega_column_loop(mega_sunflower_tile)


def mega_hay_worker():
	mega_column_loop(mega_hay_tile)


def mega_wood_worker():
	mega_column_loop(mega_wood_tile)


def mega_resource_worker():
	mega_column_loop(mega_resource_tile)


def run_mega_mapped():
	start_mega_farm(mega_mapped_worker)


def run_mega_pumpkin():
	start_mega_farm(mega_pumpkin_worker)


def run_mega_carrot():
	start_mega_farm(mega_carrot_worker)


def run_mega_sunflower():
	start_mega_farm(mega_sunflower_worker)


def run_mega_hay():
	start_mega_farm(mega_hay_worker)


def run_mega_wood():
	start_mega_farm(mega_wood_worker)


def run_mega_resource():
	start_mega_farm(mega_resource_worker)


# ============================================================
# cactus：サボテン専用
# ============================================================

def cactus_prepare_tile():
	if get_ground_type() != Grounds.Soil:
		till()

	current = get_entity_type()

	if current != None and current != Entities.Cactus:
		harvest()

	if get_entity_type() == None:
		plant(Entities.Cactus)

	water_if_needed(CACTUS_WATER_LIMIT)
	fertilize_for(Entities.Cactus)


def cactus_plant_all():
	clear()
	each_tile_by_column(cactus_prepare_tile)


def cactus_care_tile():
	if get_ground_type() != Grounds.Soil:
		till()

	current = get_entity_type()

	if current != None and current != Entities.Cactus:
		harvest()

	if get_entity_type() == None:
		plant(Entities.Cactus)

	water_if_needed(CACTUS_WATER_LIMIT)
	fertilize_for(Entities.Cactus)


def cactus_all_ready():
	size = get_world_size()
	ready = True

	move_to_pos(0, 0)

	for x in range(size):
		for y in range(size):
			cactus_care_tile()

			if get_entity_type() != Entities.Cactus:
				ready = False
			elif not can_harvest():
				ready = False

			if y < size - 1:
				move(North)

		if x < size - 1:
			move(East)
			move_to_y(0)

	return ready


def cactus_wait_until_ready():
	while not cactus_all_ready():
		pass


def cactus_try_swap_here():
	size = get_world_size()
	x = get_pos_x()
	y = get_pos_y()

	changed = False
	current = measure()

	if current == None:
		return False

	if x < size - 1:
		east_value = measure(East)

		if east_value != None and current > east_value:
			swap(East)
			changed = True
			current = measure()

	if y < size - 1:
		north_value = measure(North)

		if north_value != None and current > north_value:
			swap(North)
			changed = True

	return changed


def cactus_sort_pass():
	size = get_world_size()
	changed = False

	move_to_pos(0, 0)

	for x in range(size):
		for y in range(size):
			if cactus_try_swap_here():
				changed = True

			if y < size - 1:
				move(North)

		if x < size - 1:
			move(East)
			move_to_y(0)

	return changed


def cactus_is_sorted():
	size = get_world_size()

	move_to_pos(0, 0)

	for x in range(size):
		for y in range(size):
			current = measure()

			if current == None:
				return False

			if x < size - 1:
				east_value = measure(East)

				if east_value == None:
					return False

				if current > east_value:
					return False

			if y < size - 1:
				north_value = measure(North)

				if north_value == None:
					return False

				if current > north_value:
					return False

			if y < size - 1:
				move(North)

		if x < size - 1:
			move(East)
			move_to_y(0)

	return True


def cactus_sort_all():
	size = get_world_size()
	limit = size * size * CACTUS_SORT_LIMIT_MULTIPLIER
	count = 0

	while cactus_sort_pass():
		count += 1

		if count > limit:
			return False

	return cactus_is_sorted()


def cactus_harvest_all():
	if cactus_is_sorted():
		move_to_pos(0, 0)
		harvest()
		return True

	return False


def cactus_round():
	cactus_plant_all()
	cactus_wait_until_ready()

	if cactus_sort_all():
		cactus_harvest_all()


def run_cactus():
	while True:
		cactus_round()


# ============================================================
# maze：迷路専用
# ============================================================

def maze_cost():
	return get_world_size() * 2 ** (num_unlocked(Unlocks.Mazes) - 1)


def prepare_maze():
	clear()
	move_to_pos(0, 0)

	if get_ground_type() != Grounds.Grassland:
		till()

	plant(Entities.Bush)

	cost = maze_cost()

	if num_items(Items.Weird_Substance) < cost:
		return False

	use_item(Items.Weird_Substance, cost)

	return True


def next_pos_from_direction(x, y, direction):
	if direction == East:
		return (x + 1, y)

	if direction == West:
		return (x - 1, y)

	if direction == North:
		return (x, y + 1)

	if direction == South:
		return (x, y - 1)


def get_direction_order(tx, ty):
	x = get_pos_x()
	y = get_pos_y()

	result = []

	if tx > x:
		result.append(East)

	if tx < x:
		result.append(West)

	if ty > y:
		result.append(North)

	if ty < y:
		result.append(South)

	all_dirs = [East, North, West, South]

	for d in all_dirs:
		if d not in result:
			result.append(d)

	return result


def dfs_to_treasure(tx, ty, chain, dead):
	if get_entity_type() == Entities.Treasure:
		return True

	x = get_pos_x()
	y = get_pos_y()
	pos = (x, y)

	chain[pos] = True

	back = {
		East: West,
		West: East,
		North: South,
		South: North
	}

	directions = get_direction_order(tx, ty)

	for d in directions:
		next_pos = next_pos_from_direction(x, y, d)

		if next_pos in chain:
			continue

		if next_pos in dead:
			continue

		if can_move(d):
			move(d)

			if dfs_to_treasure(tx, ty, chain, dead):
				return True

			move(back[d])

	dead[pos] = True

	if pos in chain:
		chain.pop(pos)

	return False


def go_to_treasure():
	target = measure()

	if target == None:
		return False

	tx, ty = target

	chain = {}
	dead = {}

	return dfs_to_treasure(tx, ty, chain, dead)


def collect_or_relocate_treasure(count):
	cost = maze_cost()

	if count < MAZE_RELOCATE_COUNT:
		if num_items(Items.Weird_Substance) >= cost:
			use_item(Items.Weird_Substance, cost)
			return False

	harvest()
	return True


def maze_round():
	ok = prepare_maze()

	if not ok:
		run_mixed()
		return

	count = 0

	while True:
		found = go_to_treasure()

		if not found:
			harvest()
			return

		finished = collect_or_relocate_treasure(count)

		if finished:
			return

		count += 1


def run_maze():
	while True:
		maze_round()


# ============================================================
# dino：恐竜専用
# ============================================================

def dino_safe_move(direction):
	if move(direction):
		return True

	return False


def dino_snake_cycle_once():
	size = get_world_size()

	for i in range(size - 1):
		if not dino_safe_move(North):
			return False

	if not dino_safe_move(East):
		return False

	x = 1

	while x < size:
		if x % 2 == 1:
			for i in range(size - 2):
				if not dino_safe_move(South):
					return False
		else:
			for i in range(size - 2):
				if not dino_safe_move(North):
					return False

		if x < size - 1:
			if not dino_safe_move(East):
				return False

		x += 1

	if not dino_safe_move(South):
		return False

	for i in range(size - 1):
		if not dino_safe_move(West):
			return False

	return True


def dino_target_dirs():
	target = measure()

	if target == None:
		return [North, East, South, West]

	tx, ty = target
	x = get_pos_x()
	y = get_pos_y()

	result = []

	if tx > x:
		result.append(East)
	elif tx < x:
		result.append(West)

	if ty > y:
		result.append(North)
	elif ty < y:
		result.append(South)

	all_dirs = [North, East, South, West]

	for d in all_dirs:
		if d not in result:
			result.append(d)

	return result


def dino_chase_step():
	directions = dino_target_dirs()

	for d in directions:
		if move(d):
			return True

	return False


def dino_round():
	clear()
	move_to_pos(0, 0)

	change_hat(Hats.Dinosaur_Hat)

	if DINO_MODE == "chase":
		while dino_chase_step():
			pass
	else:
		count = 0

		while count < DINO_MAX_ROUNDS:
			if not dino_snake_cycle_once():
				break

			count += 1

	change_hat(Hats.Straw_Hat)


def run_dino():
	while True:
		dino_round()


# ============================================================
# auto_endgame：終盤自動選択
# ============================================================
# 注意：
# メガファーム系は spawn_drone 後に無限ループします。
# そのため auto_endgame は「今一番必要なモードを起動する」用途です。
# 完全に別モードへ切り替える時は、RUN_MODEを変えて再実行するのが安全です。

def need_bone():
	return num_items(Items.Bone) < AUTO_BONE_TARGET


def need_cactus():
	return num_items(Items.Cactus) < AUTO_CACTUS_TARGET


def need_carrot():
	return num_items(Items.Carrot) < AUTO_CARROT_TARGET


def need_gold():
	return num_items(Items.Gold) < AUTO_GOLD_TARGET


def need_power():
	return num_items(Items.Power) < AUTO_POWER_TARGET


def need_wood():
	return num_items(Items.Wood) < AUTO_WOOD_TARGET


def need_hay():
	return num_items(Items.Hay) < AUTO_HAY_TARGET


def run_auto_endgame():
	if need_bone():
		run_dino()
		return

	if need_cactus():
		run_cactus()
		return

	if need_carrot():
		run_mega_carrot()
		return

	if need_gold():
		run_maze()
		return

	if need_power():
		run_mega_sunflower()
		return

	if need_wood() and need_hay():
		run_mega_resource()
		return

	if need_wood():
		run_mega_wood()
		return

	if need_hay():
		run_mega_hay()
		return

	run_mega_mapped()


# ============================================================
# 実行部分
# ============================================================

if RUN_MODE == "auto_endgame":
	run_auto_endgame()

elif RUN_MODE == "mega_mapped":
	run_mega_mapped()

elif RUN_MODE == "mega_pumpkin":
	run_mega_pumpkin()

elif RUN_MODE == "mega_carrot":
	run_mega_carrot()

elif RUN_MODE == "mega_sunflower":
	run_mega_sunflower()

elif RUN_MODE == "mega_hay":
	run_mega_hay()

elif RUN_MODE == "mega_wood":
	run_mega_wood()

elif RUN_MODE == "mega_resource":
	run_mega_resource()

elif RUN_MODE == "cactus":
	run_cactus()

elif RUN_MODE == "maze":
	run_maze()

elif RUN_MODE == "dino":
	run_dino()

elif RUN_MODE == "mixed":
	run_mixed()

elif RUN_MODE == "sunflower":
	run_sunflower()