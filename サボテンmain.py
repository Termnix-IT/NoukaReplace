# ============================================================
# Ultimate Cactus Farm
# 目的：
# - サボテンを高速回収する
# - 全面サボテン → 行ソート → 列ソート → 一括収穫
#
# 方針：
# - 1行ごとにドローンを出して並列ソート
# - 1列ごとにドローンを出して並列ソート
# - 行→列を2セット行い、整列精度を高める
#
# 目標数：
# - TARGET_CACTUS を変更すればOK
# ============================================================

clear()

TARGET_CACTUS = 1000000000
WATER_LEVEL = 0.8
USE_WATER = True
USE_FERTILIZER = False


# ------------------------------------------------------------
# 共通移動
# ------------------------------------------------------------

def go_to(target_x, target_y):
	while get_pos_x() != target_x:
		if get_pos_x() < target_x:
			move(East)
		else:
			move(West)

	while get_pos_y() != target_y:
		if get_pos_y() < target_y:
			move(North)
		else:
			move(South)


# ------------------------------------------------------------
# 水やり
# ------------------------------------------------------------

def water_if_needed():
	if not USE_WATER:
		return

	while get_water() < WATER_LEVEL and num_items(Items.Water) > 0:
		use_item(Items.Water)


# ------------------------------------------------------------
# 土にする
# ------------------------------------------------------------

def ensure_soil():
	if get_ground_type() != Grounds.Soil:
		till()


# ------------------------------------------------------------
# サボテンを植える
# ------------------------------------------------------------

def prepare_cactus_tile():
	ensure_soil()

	if get_entity_type() != Entities.Cactus:
		if get_entity_type() != None:
			harvest()

		plant(Entities.Cactus)
		water_if_needed()

	if not can_harvest() and USE_FERTILIZER and num_items(Items.Fertilizer) > 0:
		use_item(Items.Fertilizer)


# ------------------------------------------------------------
# 1行分を植える
# ------------------------------------------------------------

def plant_row(row):
	def inner():
		size = get_world_size()
		go_to(0, row)

		for x in range(size):
			prepare_cactus_tile()

			if x != size - 1:
				move(East)

	return inner


# ------------------------------------------------------------
# 全面にサボテンを植える
# ------------------------------------------------------------

def plant_all_cactus():
	size = get_world_size()

	for row in range(size):
		if not spawn_drone(plant_row(row)):
			plant_row(row)()

	while num_drones() > 1:
		pass


# ------------------------------------------------------------
# 成長待ち
# 全マスが収穫可能になるまで確認
# ------------------------------------------------------------

def wait_until_all_grown():
	size = get_world_size()

	grown = False

	while not grown:
		grown = True
		go_to(0, 0)

		for y in range(size):
			for x in range(size):
				if get_entity_type() != Entities.Cactus:
					prepare_cactus_tile()
					grown = False

				elif not can_harvest():
					grown = False

					if USE_FERTILIZER and num_items(Items.Fertilizer) > 0:
						use_item(Items.Fertilizer)

					water_if_needed()

				if x != size - 1:
					move(East)

			if y != size - 1:
				go_to(0, y + 1)


# ------------------------------------------------------------
# 行ソート
# 西から東に小さい→大きい
# ------------------------------------------------------------

def sort_row(row):
	def inner():
		size = get_world_size()

		# カクテルシェーカーソート
		# 左→右、右→左を繰り返す
		for loop in range(size):
			swaps = 0

			go_to(0, row)

			for x in range(size - 1):
				current = measure()
				east = measure(East)

				if current != None and east != None:
					if current > east:
						swap(East)
						swaps += 1

				move(East)

			go_to(size - 1, row)

			for x in range(size - 1):
				current = measure()
				west = measure(West)

				if current != None and west != None:
					if current < west:
						swap(West)
						swaps += 1

				move(West)

			if swaps == 0:
				break

	return inner


# ------------------------------------------------------------
# 列ソート
# 南から北に小さい→大きい
# ------------------------------------------------------------

def sort_col(col):
	def inner():
		size = get_world_size()

		# カクテルシェーカーソート
		# 下→上、上→下を繰り返す
		for loop in range(size):
			swaps = 0

			go_to(col, 0)

			for y in range(size - 1):
				current = measure()
				north = measure(North)

				if current != None and north != None:
					if current > north:
						swap(North)
						swaps += 1

				move(North)

			go_to(col, size - 1)

			for y in range(size - 1):
				current = measure()
				south = measure(South)

				if current != None and south != None:
					if current < south:
						swap(South)
						swaps += 1

				move(South)

			if swaps == 0:
				break

	return inner


# ------------------------------------------------------------
# 全行を並列ソート
# ------------------------------------------------------------

def sort_all_rows():
	size = get_world_size()

	for row in range(size):
		if not spawn_drone(sort_row(row)):
			sort_row(row)()

	while num_drones() > 1:
		pass


# ------------------------------------------------------------
# 全列を並列ソート
# ------------------------------------------------------------

def sort_all_cols():
	size = get_world_size()

	for col in range(size):
		if not spawn_drone(sort_col(col)):
			sort_col(col)()

	while num_drones() > 1:
		pass


# ------------------------------------------------------------
# サボテン整列
# ------------------------------------------------------------

def sort_cactus_field():
	# 1周目：大きく整える
	sort_all_rows()
	sort_all_cols()

	# 2周目：補正
	sort_all_rows()
	sort_all_cols()


# ------------------------------------------------------------
# 一括収穫
# ------------------------------------------------------------

def harvest_cactus_field():
	go_to(0, 0)
	harvest()


# ------------------------------------------------------------
# 1サイクル
# ------------------------------------------------------------

def cactus_cycle():
	plant_all_cactus()
	wait_until_all_grown()
	sort_cactus_field()
	harvest_cactus_field()


# ------------------------------------------------------------
# Main
# ------------------------------------------------------------

while num_items(Items.Cactus) < TARGET_CACTUS:
	cactus_cycle()
	print("Cactus:", num_items(Items.Cactus))

print("Target reached!")