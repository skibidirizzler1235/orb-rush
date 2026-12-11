import math
import random
import turtle


WIDTH = 400
HEIGHT = 600
STEP_MS = 30

screen = turtle.Screen()
screen.setup(width=480, height=720)
screen.setworldcoordinates(-WIDTH / 2, -HEIGHT / 2, WIDTH / 2, HEIGHT / 2)
screen.title("Orb Rush - CodeHS Python")
screen.bgcolor("#0b0c2e")
screen.tracer(0, 0)

pen = turtle.Turtle()
pen.hideturtle()
pen.speed(0)
pen.penup()

UPGRADES = [
    ("mag", "Magnet", "Pulls stars toward you"),
    ("hp", "Hearts", "+1 max life every 2 levels"),
    ("fire", "Rapid fire", "Shoot faster"),
    ("pow", "Power", "Bolts hit harder"),
    ("shd", "Shield", "Shield lasts longer"),
    ("luck", "Luck", "Better rarity odds"),
]
RARITIES = [
    ("Common", 1, "#aab4d8"),
    ("Rare", 2, "#5aa9ff"),
    ("Epic", 3, "#c77dff"),
    ("Legendary", 5, "#ffb703"),
]

save_data = {
    "gems": 0,
    "best": 0,
    "levels": {item[0]: 0 for item in UPGRADES},
}
state = "menu"
run_levels = {}
player = {}
items = []
bolts = []
enemy_bolts = []
boss = None
cards = []
picked_card = -1
score = 0
combo = 1
combo_timer = 0
lives = 3
invulnerable = 0
shield_timer = 0
ticks = 0
boss_timer = 0
bosses_beaten = 0
spawn_timer = 0
fire_timer = 0
warning_timer = 0


def stat(key):
    return min(12, save_data["levels"][key] + run_levels.get(key, 0))


def max_lives():
    return 3 + stat("hp") // 2


def reset_run():
    global run_levels, player, items, bolts, enemy_bolts, boss
    global score, combo, combo_timer, lives, invulnerable, shield_timer
    global ticks, boss_timer, bosses_beaten, spawn_timer, fire_timer
    global warning_timer
    run_levels = {item[0]: 0 for item in UPGRADES}
    player = {"x": 0.0, "y": -180.0, "r": 14}
    items = []
    bolts = []
    enemy_bolts = []
    boss = None
    score = 0
    combo = 1
    combo_timer = 0
    lives = max_lives()
    invulnerable = 0
    shield_timer = 0
    ticks = 0
    boss_timer = 0
    bosses_beaten = 0
    spawn_timer = 0
    fire_timer = 0
    warning_timer = 0


def text(message, x, y, size=13, color="#f1f2ff", align="center"):
    pen.penup()
    pen.goto(x, y)
    pen.color(color)
    pen.write(message, align=align, font=("Arial", size, "bold"))


def polygon(points, fill, outline=None):
    pen.penup()
    pen.goto(points[0])
    pen.color(outline or fill, fill)
    pen.pendown()
    pen.begin_fill()
    for point in points[1:]:
        pen.goto(point)
    pen.goto(points[0])
    pen.end_fill()
    pen.penup()


def rectangle(x, y, width, height, fill, outline=None):
    left = x - width / 2
    bottom = y - height / 2
    polygon(
        [
            (left, bottom),
            (left + width, bottom),
            (left + width, bottom + height),
            (left, bottom + height),
        ],
        fill,
        outline,
    )


def circle(x, y, radius, fill, outline=None):
    pen.penup()
    pen.goto(x, y - radius)
    pen.setheading(0)
    pen.color(outline or fill, fill)
    pen.pendown()
    pen.begin_fill()
    pen.circle(radius)
    pen.end_fill()
    pen.penup()


def line(x1, y1, x2, y2, color, width=2):
    pen.penup()
    pen.goto(x1, y1)
    pen.color(color)
    pen.pensize(width)
    pen.pendown()
    pen.goto(x2, y2)
    pen.penup()
    pen.pensize(1)


def star_points(x, y, radius, angle=0):
    points = []
    for index in range(10):
        size = radius if index % 2 == 0 else radius * 0.45
        theta = angle + index * math.pi / 5
        points.append((x + math.cos(theta) * size, y + math.sin(theta) * size))
    return points


def rarity_roll(luck):
    value = random.random() * 100 + luck * 1.5
    if value >= 100:
        return 3
    if value >= 90:
        return 2
    if value >= 63:
        return 1
    return 0


def start_game():
    global state
    reset_run()
    state = "play"


def open_shop():
    global state
    state = "shop"


def back_to_menu():
    global state
    state = "menu"


def buy_upgrade(index):
    if index < 0 or index >= len(UPGRADES):
        return
    key, name, _ = UPGRADES[index]
    level = save_data["levels"][key]
    cost = 40 + 20 * level
    if level < 12 and save_data["gems"] >= cost:
        save_data["gems"] -= cost
        save_data["levels"][key] += 1


def buy_box():
    if save_data["gems"] < 30:
        return
    choices = [item for item in UPGRADES if save_data["levels"][item[0]] < 12]
    if not choices:
        return
    save_data["gems"] -= 30
    key, _, _ = random.choice(choices)
    rarity = RARITIES[rarity_roll(save_data["levels"]["luck"])]
    save_data["levels"][key] = min(12, save_data["levels"][key] + rarity[1])


def choose_card(index):
    global picked_card, lives
    if state != "card" or picked_card >= 0 or index < 0 or index >= len(cards):
        return
    picked_card = index
    key = cards[index]["key"]
    amount = RARITIES[cards[index]["rarity"]][1]
    run_levels[key] = min(run_levels[key] + amount, 12 - save_data["levels"][key])
    lives = min(lives + 1, max_lives())


def continue_game():
    global state
    if state == "card" and picked_card >= 0:
        state = "play"


def key_move(dx, dy):
    if state != "play":
        return
    player["x"] = max(-WIDTH / 2 + 16, min(WIDTH / 2 - 16, player["x"] + dx))
    player["y"] = max(-HEIGHT / 2 + 16, min(HEIGHT / 2 - 16, player["y"] + dy))


def mouse_move(x, y):
    if state == "play":
        player["x"] = max(-WIDTH / 2 + 16, min(WIDTH / 2 - 16, x))
        player["y"] = max(-HEIGHT / 2 + 16, min(HEIGHT / 2 - 16, y))


def on_key(key):
    if key in ("Left", "a"):
        key_move(-18, 0)
    elif key in ("Right", "d"):
        key_move(18, 0)
    elif key in ("Up", "w"):
        key_move(0, 18)
    elif key == "Down":
        key_move(0, -18)
    elif key == "s":
        if state in ("menu", "over"):
            open_shop()
        else:
            key_move(0, -18)
    elif key in ("Return", "space"):
        if state in ("menu", "over"):
            start_game()
        elif state == "card":
            continue_game()
    elif key == "m":
        back_to_menu()
    elif key == "x" and state == "shop":
        buy_box()
    elif key in ("1", "2", "3", "4", "5", "6"):
        index = int(key) - 1
        if state == "shop":
            buy_upgrade(index)
        elif state == "card":
            choose_card(index)
    elif key == "c":
        continue_game()
    elif key == "Escape":
        back_to_menu()


def spawn_wall():
    cell = WIDTH / 7
    gap = random.randrange(0, 5)
    speed = 2 + min(ticks / 3600, 1) * 1.2
    for index in range(7):
        if index in (gap, gap + 1):
            continue
        items.append(
            {"kind": "wall", "x": -WIDTH / 2 + cell * (index + 0.5),
             "y": HEIGHT / 2 + 25, "size": cell - 6, "vy": speed}
        )


def spawn_item():
    chance = random.random()
    x = random.uniform(-WIDTH / 2 + 20, WIDTH / 2 - 20)
    if ticks > 500 and chance < 0.07 and not any(
        item["kind"] == "wall" and item["y"] > 0 for item in items
    ):
        spawn_wall()
        return
    if ticks > 240 and 0.07 <= chance < 0.17:
        rage_chance = min(1.0, 0.20 + bosses_beaten * 0.05)
        items.append(
            {
                "kind": "dash", "x": x, "y": HEIGHT / 2 + 24,
                "size": 28, "hp": 2, "phase": 0, "timer": 0,
                "target_y": random.uniform(60, 180), "angle": -math.pi / 2,
                "rage": random.random() < rage_chance, "dash_left": 0,
            }
        )
        return
    if chance < 0.50:
        kind = "hazard"
        size = random.uniform(26, 42)
        speed = 2 + min(ticks / 3600, 1) * 3 + random.random()
    elif chance < 0.93:
        kind = "star"
        size = 11
        speed = 2 + min(ticks / 3600, 1) * 1.5
    else:
        kind = "power"
        size = 13
        speed = 2.2
    items.append({"kind": kind, "x": x, "y": HEIGHT / 2 + 20,
                  "size": size, "vy": speed, "angle": 0})


def spawn_boss():
    global boss, warning_timer
    hp = 25 + 20 * bosses_beaten
    boss = {
        "x": 0, "y": HEIGHT / 2 + 60, "width": 96, "height": 56,
        "level": bosses_beaten, "hp": hp, "max_hp": hp,
        "vx": 1.4 + bosses_beaten * 0.2, "attack_timer": 60,
    }
    warning_timer = 110


def boss_attack():
    pattern = random.randrange(3)
    speed = 2.6 + boss["level"] * 0.25
    if pattern == 0:
        for offset in range(-2, 3):
            angle = -math.pi / 2 + offset * 0.3
            enemy_bolts.append(
                {"x": boss["x"], "y": boss["y"] - 20,
                 "vx": math.cos(angle) * speed, "vy": math.sin(angle) * speed}
            )
    elif pattern == 1:
        angle_to_player = math.atan2(
            player["y"] - boss["y"], player["x"] - boss["x"]
        )
        for offset in (-1, 0, 1):
            angle = angle_to_player + offset * 0.12
            enemy_bolts.append(
                {"x": boss["x"], "y": boss["y"] - 20,
                 "vx": math.cos(angle) * (speed + 1),
                 "vy": math.sin(angle) * (speed + 1)}
            )
    else:
        origin = random.random() * 2 * math.pi
        for index in range(12):
            angle = origin + index * 2 * math.pi / 12
            enemy_bolts.append(
                {"x": boss["x"], "y": boss["y"],
                 "vx": math.cos(angle) * speed, "vy": math.sin(angle) * speed}
            )


def hit_circle(a_x, a_y, b_x, b_y, radius):
    return (a_x - b_x) ** 2 + (a_y - b_y) ** 2 < radius ** 2


def game_over():
    global state
    state = "over"
    gems = score // 25 + 10 * bosses_beaten
    save_data["gems"] += gems
    if score > save_data["best"]:
        save_data["best"] = score


def hurt():
    global lives, invulnerable, shield_timer, combo, state
    if invulnerable > 0:
        return
    if shield_timer > 0:
        shield_timer = 0
        invulnerable = 40
        return
    lives -= 1
    invulnerable = 80
    combo = 1
    if lives <= 0:
        game_over()


def defeat_boss():
    global boss, boss_timer, bosses_beaten, score, state, cards, picked_card, lives
    global items
    score += 200 * (boss["level"] + 1)
    bosses_beaten += 1
    items = [item for item in items if item["kind"] in ("star", "power")]
    for index in range(9):
        items.append(
            {"kind": "star", "x": -WIDTH / 2 + 30 + index * 42,
             "y": HEIGHT / 2 + 20 + index * 12, "size": 11,
             "vy": 2.5, "angle": 0}
        )
    boss = None
    boss_timer = 0
    state = "card"
    picked_card = -1
    cards = [
        {"key": random.choice(UPGRADES)[0],
         "rarity": rarity_roll(stat("luck"))}
        for _ in range(3)
    ]


def update_dash(item):
    phase = item["phase"]
    if phase == 0:
        item["y"] -= 3
        if item["y"] <= item["target_y"]:
            item["phase"] = 1
            item["timer"] = 55
    elif phase in (1, 3):
        item["angle"] = math.atan2(
            player["y"] - item["y"], player["x"] - item["x"]
        )
        item["timer"] -= 1
        if item["timer"] <= 0:
            if phase == 1:
                item["phase"] = 2
                if item["rage"]:
                    distance = math.hypot(
                        player["x"] - item["x"], player["y"] - item["y"]
                    )
                    item["dash_left"] = distance / 9
            else:
                item["phase"] = 4
    else:
        item["x"] += math.cos(item["angle"]) * 9
        item["y"] += math.sin(item["angle"]) * 9
        if phase == 2 and item["rage"]:
            item["dash_left"] -= 1
            if item["dash_left"] <= 0:
                item["phase"] = 3
                item["timer"] = 55


def update_game():
    global ticks, boss_timer, spawn_timer, fire_timer, combo_timer
    global invulnerable, shield_timer, warning_timer, score, combo
    global boss
    ticks += 1
    if boss is None:
        boss_timer += 1
    fire_timer -= 1
    if fire_timer <= 0:
        fire_timer = max(7, int(26 - stat("fire") * 1.5))
        bolts.append({"x": player["x"], "y": player["y"] + 15})

    if boss is None and boss_timer >= 2700:
        spawn_boss()
    spawn_timer -= 1
    if spawn_timer <= 0:
        spawn_item()
        spawn_timer = 55 if boss else max(14, 38 - ticks // 100)

    if combo_timer > 0:
        combo_timer -= 1
        if combo_timer == 0:
            combo = 1
    if invulnerable > 0:
        invulnerable -= 1
    if shield_timer > 0:
        shield_timer -= 1
    if warning_timer > 0:
        warning_timer -= 1

    if boss is not None:
        if boss["y"] > 220:
            boss["y"] -= 1.5
        else:
            boss["x"] += boss["vx"]
            if boss["x"] < -140 or boss["x"] > 140:
                boss["vx"] *= -1
            boss["attack_timer"] -= 1
            if boss["attack_timer"] <= 0:
                boss_attack()
                boss["attack_timer"] = max(40, 85 - boss["level"] * 8)
        if (abs(player["x"] - boss["x"]) < boss["width"] / 2 + 10
                and abs(player["y"] - boss["y"]) < boss["height"] / 2 + 10):
            hurt()

    magnet_radius = stat("mag") * 35
    for item in items[:]:
        if item["kind"] == "dash":
            update_dash(item)
        else:
            item["y"] -= item["vy"]
            if "angle" in item:
                item["angle"] += 0.06
        if item["kind"] == "star" and magnet_radius > 0:
            if hit_circle(item["x"], item["y"], player["x"], player["y"],
                          magnet_radius + player["r"]):
                dx = player["x"] - item["x"]
                dy = player["y"] - item["y"]
                distance = math.hypot(dx, dy) or 1
                item["x"] += dx / distance * 5
                item["y"] += dy / distance * 5
        if (item["y"] < -HEIGHT / 2 - 40
                or (item["kind"] == "dash"
                    and (item["y"] > HEIGHT / 2 + 90
                         or abs(item["x"]) > WIDTH / 2 + 60))):
            items.remove(item)
            continue

        distance = item["size"] / 2 + player["r"]
        if item["kind"] in ("hazard", "dash") and hit_circle(
                item["x"], item["y"], player["x"], player["y"], distance):
            if item["kind"] == "dash" and item["rage"] and item["phase"] in (2, 3):
                if item["phase"] == 2:
                    item["phase"] = 3
                    item["timer"] = 55
            else:
                items.remove(item)
            hurt()
        elif item["kind"] == "wall" and (
                abs(item["x"] - player["x"]) < item["size"] / 2 + player["r"]
                and abs(item["y"] - player["y"]) < item["size"] / 2 + player["r"]):
            hurt()
        elif item["kind"] == "star" and hit_circle(
                item["x"], item["y"], player["x"], player["y"],
                item["size"] + player["r"]):
            items.remove(item)
            score += 10 * combo
            combo = min(combo + 1, 9)
            combo_timer = 140
        elif item["kind"] == "power" and hit_circle(
                item["x"], item["y"], player["x"], player["y"],
                item["size"] + player["r"]):
            items.remove(item)
            shield_timer = 300 + 60 * stat("shd")
        if state != "play":
            return

    damage = 1 + stat("pow") * 0.5
    for bolt in bolts[:]:
        bolt["y"] += 9
        removed = bolt["y"] > HEIGHT / 2 + 10
        if not removed:
            for item in items[:]:
                if item["kind"] not in ("hazard", "wall", "dash"):
                    continue
                if (abs(item["x"] - bolt["x"]) < item["size"] / 2 + 3
                        and abs(item["y"] - bolt["y"]) < item["size"] / 2 + 6):
                    removed = True
                    if item["kind"] == "dash":
                        item["hp"] -= damage
                        if item["hp"] <= 0:
                            items.remove(item)
                            score += 8
                    elif item["kind"] == "hazard":
                        items.remove(item)
                        score += 3
                    break
        if not removed and boss is not None and (
                abs(bolt["x"] - boss["x"]) < boss["width"] / 2
                and abs(bolt["y"] - boss["y"]) < boss["height"] / 2):
            boss["hp"] -= damage
            removed = True
        if removed:
            bolts.remove(bolt)

    if boss is not None and boss["hp"] <= 0:
        defeat_boss()
        return

    for bolt in enemy_bolts[:]:
        bolt["x"] += bolt["vx"]
        bolt["y"] += bolt["vy"]
        if (abs(bolt["x"]) > WIDTH / 2 + 10
                or abs(bolt["y"]) > HEIGHT / 2 + 10):
            enemy_bolts.remove(bolt)
        elif hit_circle(bolt["x"], bolt["y"], player["x"], player["y"], 17):
            enemy_bolts.remove(bolt)
            hurt()
            if state != "play":
                return


def draw_world():
    for index in range(48):
        x = ((index * 97) % WIDTH) - WIDTH / 2
        y = (((index * 61) + ticks * (1 + index % 3)) % HEIGHT) - HEIGHT / 2
        circle(x, y, 1.5 if index % 3 else 2, "#777cae")

    for item in items:
        kind = item["kind"]
        if kind == "hazard":
            rectangle(item["x"], item["y"], item["size"], item["size"],
                      "#e43145", "#ff8a8f")
        elif kind == "wall":
            rectangle(item["x"], item["y"], item["size"], item["size"],
                      "#3a3f9e", "#c4ccff")
        elif kind == "star":
            polygon(star_points(item["x"], item["y"], item["size"] + 3,
                                item["angle"]), "#ffd84a")
        elif kind == "power":
            circle(item["x"], item["y"], item["size"], "#5ef2c0")
            line(item["x"] - 5, item["y"], item["x"] + 5, item["y"],
                 "#14153a", 3)
            line(item["x"], item["y"] - 5, item["x"], item["y"] + 5,
                 "#14153a", 3)
        elif kind == "dash":
            angry = item["phase"] >= 3
            color = "#ff304f" if angry else "#ff9f43"
            angle = item["angle"] if item["phase"] else -math.pi / 2
            if item["phase"] in (1, 3):
                end_x = item["x"] + math.cos(angle) * 700
                end_y = item["y"] + math.sin(angle) * 700
                line(item["x"], item["y"], end_x, end_y, color)
            points = []
            for dx, dy in ((18, 0), (-14, -14), (-6, 0), (-14, 14)):
                points.append((
                    item["x"] + dx * math.cos(angle) - dy * math.sin(angle),
                    item["y"] + dx * math.sin(angle) + dy * math.cos(angle),
                ))
            polygon(points, color)

    for bolt in bolts:
        line(bolt["x"], bolt["y"] - 7, bolt["x"], bolt["y"] + 7, "#d6fff4", 3)
    for bolt in enemy_bolts:
        circle(bolt["x"], bolt["y"], 5, "#ff7ad9")

    if boss is not None:
        rectangle(boss["x"], boss["y"], boss["width"], boss["height"], "#7c3aed")
        polygon([
            (boss["x"] - 48, boss["y"] + 28),
            (boss["x"] - 36, boss["y"] + 44),
            (boss["x"] - 22, boss["y"] + 28),
            (boss["x"], boss["y"] + 46),
            (boss["x"] + 22, boss["y"] + 28),
            (boss["x"] + 36, boss["y"] + 44),
            (boss["x"] + 48, boss["y"] + 28),
        ], "#ff8a3d")
        circle(boss["x"] - 18, boss["y"] + 4, 8, "#ffd84a")
        circle(boss["x"] + 18, boss["y"] + 4, 8, "#ffd84a")
        rectangle(0, 270, WIDTH * max(0, boss["hp"]) / boss["max_hp"], 8,
                  "#c77dff")

    if invulnerable == 0 or ticks // 5 % 2 == 0:
        circle(player["x"], player["y"], player["r"], "#5ef2c0")
        circle(player["x"] - 4, player["y"] + 3, 2, "#14153a")
        circle(player["x"] + 4, player["y"] + 3, 2, "#14153a")
    if shield_timer > 0:
        circle(player["x"], player["y"], player["r"] + 8, "#a7fff0")

    rectangle(0, 280, WIDTH, 40, "#11132f")
    text(str(score), -180, 268, 18, "#f1f2ff", "left")
    text("♥ " * max(0, lives), 180, 268, 18, "#ff5a5f", "right")
    if combo > 1:
        text("Combo x" + str(combo), -180, 242, 12, "#ffd84a", "left")
    if warning_timer > 0 and warning_timer // 10 % 2:
        text("BOSS INCOMING", 0, 0, 24, "#ff5a5f")


def draw_menu():
    text("ORB RUSH", 0, 120, 27, "#5ef2c0")
    text("Best score: " + str(save_data["best"]), 0, 80, 14)
    text("Gems: " + str(save_data["gems"]), 0, 52, 16, "#ffd84a")
    text("ENTER: Play", 0, 5, 17, "#5ef2c0")
    text("S: Upgrade shop", 0, -28, 14)
    text("Move with arrows or WASD; click to steer.", 0, -78, 11)
    text("Shoot automatically. Collect stars and dodge.", 0, -100, 11)
    text("Angry dashers turn red and charge twice.", 0, -122, 11, "#ff9f43")


def draw_shop():
    text("UPGRADE SHOP", 0, 220, 22, "#5ef2c0")
    text("Gems: " + str(save_data["gems"]), 0, 190, 15, "#ffd84a")
    for index, (key, name, description) in enumerate(UPGRADES):
        y = 145 - index * 48
        level = save_data["levels"][key]
        cost = 40 + 20 * level
        suffix = "MAX" if level >= 12 else str(cost) + " gems"
        text(str(index + 1) + ". " + name + " Lv " + str(level),
             0, y, 14, "#f1f2ff")
        text(description + "  (" + suffix + ")", 0, y - 18, 10, "#9aa0cf")
    text("X: Chance box (30 gems)", 0, -175, 13, "#ffd84a")
    text("M: Back to menu", 0, -210, 13)


def draw_cards():
    text("BOSS DOWN!", 0, 205, 24, "#5ef2c0")
    text("Choose a mystery upgrade. You heal 1 life.", 0, 170, 12)
    for index, card in enumerate(cards):
        x = (index - 1) * 120
        if picked_card < 0:
            text(str(index + 1) + ". ?", x, 20, 24, "#ffd84a")
        else:
            name, amount, color = RARITIES[card["rarity"]]
            upgrade_name = next(item[1] for item in UPGRADES
                                if item[0] == card["key"])
            text(name, x, 55, 13, color)
            text(upgrade_name, x, 20, 12)
            text("+" + str(amount), x, -10, 20, "#ffd84a")
    if picked_card >= 0:
        text("C: Continue", 0, -100, 16, "#5ef2c0")


def draw_game_over():
    gems = score // 25 + 10 * bosses_beaten
    text("ORB DOWN", 0, 140, 27, "#ff5a5f")
    text("Score: " + str(score), 0, 95, 20)
    text("Best: " + str(save_data["best"]), 0, 65, 14)
    text("Bosses beaten: " + str(bosses_beaten), 0, 35, 14)
    text("Gems earned: " + str(gems), 0, 0, 16, "#ffd84a")
    text("ENTER: Play again", 0, -55, 16, "#5ef2c0")
    text("S: Upgrade shop", 0, -88, 14)
    text("M: Main menu", 0, -118, 14)


def draw():
    pen.clear()
    draw_world()
    if state == "menu":
        draw_menu()
    elif state == "shop":
        draw_shop()
    elif state == "card":
        draw_cards()
    elif state == "over":
        draw_game_over()


def loop():
    if state == "play":
        update_game()
    draw()
    screen.update()
    screen.ontimer(loop, STEP_MS)


reset_run()
screen.listen()
for key in ("Left", "Right", "Up", "Down", "a", "d", "w", "s",
            "Return", "space", "m", "x", "1", "2", "3", "4", "5", "6",
            "c", "Escape"):
    screen.onkey(lambda pressed=key: on_key(pressed), key)
screen.onclick(mouse_move)
loop()
screen.mainloop()
