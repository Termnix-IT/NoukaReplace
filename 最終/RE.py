# =========================
# 完全自動化 / Fastest_Reset 用
# 安全アンロック管理版
# 目的：Unlocks.Leaderboard を解放する
# =========================


# ==================================================
# 基本移動・補助
# ==================================================

def go_to(x, y):
	n = get_world_size()

	while get_pos_x() != x:
		if (x - get_pos_x()) % n < (get_pos_x() - x) % n:
			move(East)
		else:
			move(West)

	while get_pos_y() != y:
		if (y - get_pos_y()) % n < (get_pos_y() - y) % n:
			move(North)
		else:
			move(South)


def go_origin():
	go_to(0, 0)


def fill_water():
	while get_water() < 0.7 and num_items(Items.Water) > 0:
		if not use_item(Items.Water):
			break


def wait_fertilizer(amount):
	while num_items(Items.Fertilizer) < amount:
		do_a_flip()


def safe_clear():
	clear()
	go_origin()


# ==================================================
# 安全アンロック管理
# ==================================================

def is_unlocked(target):
	return num_unlocked(target) > 0


def farm_cost(cost):
	if cost == None:
		return

	for item in cost:
		need = cost[item]

		if num_items(item) < need:
			farm_item_to(item, need + 100)


def ensure_unlock(target):
	if is_unlocked(target):
		return True

	while not is_unlocked(target):
		cost = get_cost(target)

		if cost != None:
			farm_cost(cost)

		if unlock(target):
			return True

		# 保険：低級素材を少し積む
		if num_items(Items.Hay) < 1000:
			hay_to(1000)

		if num_items(Items.Wood) < 1000:
			bush_to(1000)

	return True


def ensure_level(target, level):
	while num_unlocked(target) < level:
		cost = get_cost(target)

		if cost != None:
			farm_cost(cost)

		if not unlock(target):
			# 失敗時の保険
			if num_items(Items.Hay) < 1000:
				hay_to(1000)

			if num_items(Items.Wood) < 1000:
				bush_to(1000)


def ensure_pumpkins():
	if is_unlocked(Unlocks.Pumpkins):
		return True

	while not is_unlocked(Unlocks.Pumpkins):
		cost = get_cost(Unlocks.Pumpkins)

		if cost != None:
			farm_cost(cost)

		# Pumpkin解放に必要になりやすい素材の保険
		if num_items(Items.Wood) < 1000:
			if is_unlocked(Unlocks.Trees):
				tree_to(1000)
			else:
				bush_to(1000)

		if not is_unlocked(Unlocks.Carrots):
			ensure_unlock(Unlocks.Carrots)

		if num_items(Items.Carrot) < 500:
			carrot_to(500)

		unlock(Unlocks.Pumpkins)

	return True


def farm_item_to(item, target):
	if item == Items.Hay:
		hay_to(target)

	elif item == Items.Wood:
		if is_unlocked(Unlocks.Trees):
			tree_to(target)
		else:
			bush_to(target)

	elif item == Items.Carrot:
		ensure_unlock(Unlocks.Carrots)
		carrot_to(target)

	elif item == Items.Pumpkin:
		ensure_pumpkins()
		pumpkin_to(target)

	elif item == Items.Cactus:
		ensure_unlock(Unlocks.Cactus)
		cactus_to(target)

	elif item == Items.Weird_Substance:
		weird_to(target)

	elif item == Items.Gold:
		ensure_unlock(Unlocks.Mazes)
		gold_to(target)

	elif item == Items.Bone:
		ensure_unlock(Unlocks.Dinosaurs)
		bone_to(target)


# ==================================================
# 基本農業
# ==================================================

def hay_to(target):
	while num_items(Items.Hay) < target:
		n = get_world_size()

		for x in range(n):
			for y in range(n):
				if can_harvest():
					harvest()
				move(North)

			move(East)


def bush_to(target):
	while num_items(Items.Wood) < target:
		n = get_world_size()

		for x in range(n):
			for y in range(n):
				if can_harvest():
					harvest()

				plant(Entities.Bush)
				move(North)

			move(East)


def tree_to(target):
	# Tree未解放ならBushでWoodを稼ぐ
	if not is_unlocked(Unlocks.Trees):
		bush_to(target)
		return

	while num_items(Items.Wood) < target:
		n = get_world_size()

		for x in range(n):
			for y in range(n):
				if can_harvest():
					harvest()

				if (get_pos_x() + get_pos_y()) % 2 == 0:
					plant(Entities.Tree)
				else:
					plant(Entities.Bush)

				fill_water()
				move(North)

			move(East)


def carrot_to(target):
	if not is_unlocked(Unlocks.Carrots):
		ensure_unlock(Unlocks.Carrots)

	while num_items(Items.Carrot) < target:
		if num_items(Items.Hay) < 50:
			hay_to(num_items(Items.Hay) + 1000)

		if num_items(Items.Wood) < 50:
			if is_unlocked(Unlocks.Trees):
				tree_to(num_items(Items.Wood) + 1000)
			else:
				bush_to(num_items(Items.Wood) + 1000)

		n = get_world_size()

		for x in range(n):
			for y in range(n):
				if get_ground_type() != Grounds.Soil:
					till()

				if can_harvest():
					harvest()

				plant(Entities.Carrot)
				fill_water()
				move(North)

			move(East)


# ==================================================
# かぼちゃ
# ==================================================

def pumpkin_to(target):
	# ここが今回の重要修正ポイント
	# Pumpkin未解放なら絶対に植えない
	if not is_unlocked(Unlocks.Pumpkins):
		ensure_pumpkins()

	while num_items(Items.Pumpkin) < target:
		if not is_unlocked(Unlocks.Pumpkins):
			ensure_pumpkins()

		if num_items(Items.Carrot) < 200:
			carrot_to(num_items(Items.Carrot) + 2000)

		n = get_world_size()
		ready = set()

		while len(ready) < n * n:
			for x in range(n):
				for y in range(n):
					go_to(x, y)

					if get_ground_type() != Grounds.Soil:
						till()

					if get_entity_type() == Entities.Pumpkin and can_harvest():
						ready.add((x, y))
					else:
						plant(Entities.Pumpkin)
						fill_water()

		go_to(0, 0)
		if can_harvest():
			harvest()


# ==================================================
# 仙人掌
# ==================================================

def cactus_to(target):
	if not is_unlocked(Unlocks.Cactus):
		ensure_unlock(Unlocks.Cactus)

	while num_items(Items.Cactus) < target:
		if num_items(Items.Pumpkin) < 200:
			ensure_pumpkins()
			pumpkin_to(num_items(Items.Pumpkin) + 2000)

		n = get_world_size()

		for x in range(n):
			for y in range(n):
				if get_ground_type() != Grounds.Soil:
					till()

				if can_harvest():
					harvest()

				plant(Entities.Cactus)
				fill_water()
				move(North)

			move(East)

		# 縦方向ソート
		for x in range(n):
			for loop in range(n):
				for y in range(n - 1):
					go_to(x, y)

					if measure() > measure(North):
						swap(North)

		# 横方向ソート
		for y in range(n):
			for loop in range(n):
				for x in range(n - 1):
					go_to(x, y)

					if measure() > measure(East):
						swap(East)

		go_to(0, 0)

		if can_harvest():
			harvest()


# ==================================================
# 奇妙な物質
# ==================================================

def weird_to(target):
	while num_items(Items.Weird_Substance) < target:
		if num_items(Items.Hay) < 100:
			hay_to(num_items(Items.Hay) + 2000)

		if num_items(Items.Wood) < 100:
			if is_unlocked(Unlocks.Trees):
				tree_to(num_items(Items.Wood) + 2000)
			else:
				bush_to(num_items(Items.Wood) + 2000)

		if not is_unlocked(Unlocks.Fertilizer):
			ensure_unlock(Unlocks.Fertilizer)

		wait_fertilizer(20)

		n = get_world_size()

		for x in range(n):
			for y in range(n):
				if get_ground_type() != Grounds.Soil:
					till()

				if can_harvest():
					harvest()

				plant(Entities.Carrot)

				while not can_harvest():
					if num_items(Items.Fertilizer) <= 0:
						wait_fertilizer(20)

					use_item(Items.Fertilizer)

				harvest()
				move(North)

			move(East)


# ==================================================
# 迷宮 / Gold
# ==================================================

def opposite(d):
	if d == North:
		return South
	if d == South:
		return North
	if d == East:
		return West
	return East


def turn_right(d):
	if d == North:
		return East
	if d == East:
		return South
	if d == South:
		return West
	return North


def turn_left(d):
	if d == North:
		return West
	if d == West:
		return South
	if d == South:
		return East
	return North


def try_move(d):
	x = get_pos_x()
	y = get_pos_y()

	move(d)

	return get_pos_x() != x or get_pos_y() != y


def solve_maze_once():
	d = North

	while True:
		if get_entity_type() == Entities.Treasure:
			while get_entity_type() == Entities.Treasure and num_items(Items.Weird_Substance) > 0:
				substance = get_world_size() * 2 ** (num_unlocked(Unlocks.Mazes) - 1)

				if not use_item(Items.Weird_Substance, substance):
					break

			if get_entity_type() == Entities.Treasure:
				harvest()

			return

		r = turn_right(d)

		if try_move(r):
			d = r
		elif try_move(d):
			pass
		elif try_move(turn_left(d)):
			d = turn_left(d)
		else:
			d = opposite(d)
			try_move(d)


def gold_to(target):
	if not is_unlocked(Unlocks.Mazes):
		ensure_unlock(Unlocks.Mazes)

	while num_items(Items.Gold) < target:
		if num_items(Items.Weird_Substance) < 1500:
			if is_unlocked(Unlocks.Trees):
				tree_to(num_items(Items.Wood) + 40000)
			else:
				bush_to(num_items(Items.Wood) + 40000)

			hay_to(num_items(Items.Hay) + 40000)
			weird_to(2000)

		safe_clear()

		if can_harvest():
			harvest()

		plant(Entities.Bush)

		substance = get_world_size() * 2 ** (num_unlocked(Unlocks.Mazes) - 1)
		use_item(Items.Weird_Substance, substance)

		solve_maze_once()


# ==================================================
# 恐竜 / Bone
# ==================================================

def repeat_move(d, count):
	for i in range(count):
		if not move(d):
			return False

	return True


def dino_pattern_once():
	n = get_world_size()
	max_i = n - 1

	if not repeat_move(North, max_i):
		return False

	if not repeat_move(East, max_i):
		return False

	if not repeat_move(South, 1):
		return False

	for i in range(n // 2):
		if not repeat_move(West, max_i - 1):
			return False

		if not repeat_move(South, 1):
			return False

		if not repeat_move(East, max_i - 1):
			return False

		if i != n // 2 - 1:
			if not repeat_move(South, 1):
				return False

	return True


def bone_to(target):
	if not is_unlocked(Unlocks.Dinosaurs):
		ensure_unlock(Unlocks.Dinosaurs)

	while num_items(Items.Bone) < target:
		if num_items(Items.Cactus) < 2000:
			if not is_unlocked(Unlocks.Cactus):
				ensure_unlock(Unlocks.Cactus)

			cactus_to(num_items(Items.Cactus) + 10000)

		safe_clear()
		change_hat(Hats.Dinosaur_Hat)

		while num_items(Items.Bone) < target and num_items(Items.Cactus) > 1000:
			if not dino_pattern_once():
				change_hat(Hats.Straw_Hat)
				go_origin()
				change_hat(Hats.Dinosaur_Hat)

		change_hat(Hats.Straw_Hat)


# ==================================================
# メイン処理
# ==================================================

safe_clear()

# 1. 最初の基礎素材
hay_to(500)

ensure_unlock(Unlocks.Plant)
ensure_unlock(Unlocks.Expand)

# 2. Carrot解放
bush_to(1000)
ensure_unlock(Unlocks.Carrots)

# 拡張できるなら少し進める
ensure_level(Unlocks.Expand, 2)

# 3. Tree解放
bush_to(2000)
carrot_to(1000)
ensure_unlock(Unlocks.Trees)

ensure_level(Unlocks.Expand, 3)

# 4. Pumpkin解放
tree_to(3000)
carrot_to(2000)
ensure_pumpkins()

# ここから先で初めてpumpkin_to()を許可
pumpkin_to(3000)

# 5. Watering / Fertilizer / Cactus
tree_to(12000)
hay_to(12000)
carrot_to(8000)
pumpkin_to(6000)

ensure_unlock(Unlocks.Watering)
ensure_unlock(Unlocks.Fertilizer)
ensure_unlock(Unlocks.Cactus)

# 6. 拡張
tree_to(15000)
hay_to(15000)
carrot_to(10000)
pumpkin_to(8000)

ensure_level(Unlocks.Expand, 7)

# 7. Cactus生産とDinosaurs
cactus_to(8000)
ensure_unlock(Unlocks.Dinosaurs)

# 8. 基礎強化
tree_to(50000)
hay_to(50000)
carrot_to(25000)
pumpkin_to(15000)

ensure_level(Unlocks.Speed, 5)
ensure_level(Unlocks.Grass, 3)
ensure_level(Unlocks.Trees, 3)
ensure_level(Unlocks.Carrots, 3)
ensure_level(Unlocks.Pumpkins, 3)

# 9. Maze解放準備
tree_to(400000)
hay_to(400000)
carrot_to(60000)
pumpkin_to(20000)

weird_to(10000)
ensure_unlock(Unlocks.Mazes)

# 10. Gold
gold_to(1000000)

# 11. Bone
bone_to(2000000)

# 12. Leaderboard解放
while not is_unlocked(Unlocks.Leaderboard):
	cost = get_cost(Unlocks.Leaderboard)

	if cost != None:
		farm_cost(cost)

	if unlock(Unlocks.Leaderboard):
		break

	# 保険
	if num_items(Items.Gold) < 1000000:
		gold_to(1000000)

	if num_items(Items.Bone) < 2000000:
		bone_to(2000000)

	if num_items(Items.Cactus) < 20000:
		cactus_to(20000)

print("完全自動化クリア")