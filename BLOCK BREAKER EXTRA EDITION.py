import turtle
import random
import time
import math

# ============================================================
# BLOCK BREAKER: DELTARUINED EDITION
# ============================================================
# It began life as Block Breaker.
# That was a long time ago.
# ============================================================

SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
HALF_W = SCREEN_WIDTH // 2
HALF_H = SCREEN_HEIGHT // 2

FPS = 60
FRAME_DELAY = 1 / FPS

PADDLE_SPEED = 32
PADDLE_LIMIT = 340

INITIAL_BALL_SPEED_X = 3.0
INITIAL_BALL_SPEED_Y = 3.6
BALL_MAX_SPEED = 9.0

BLOCK_ROWS = 6
BLOCK_COLUMNS = 10
BLOCK_START_X = -315
BLOCK_START_Y = 230
BLOCK_SPACING_X = 70
BLOCK_SPACING_Y = 34

LIVES_START = 3

BLOCK_COLORS = [
    "#ff4d6d", "#ff9e00", "#ffd60a", "#70e000",
    "#00bbf9", "#9b5de5", "#f15bb5", "#00f5d4"
]

DELTARUNE_LINES = [
    "KRIS: ...",
    "SUSIE: Why are the bricks fighting back?",
    "RALSEI: Maybe if we're gentle...? No?",
    "ROUXLS: THOUST HATH ACTIVATED NONSENSE MODE",
    "SPAMTON: [[Hyperlink Blocked]]",
    "NOELLE: This doesn't seem safe...",
    "BERDLY: Clearly I am winning.",
    "LANCER: I'M HELPING!!!",
    "KING: Foolish lightner.",
    "QUEEN: LOL"
]

MENU_OPTIONS = [
    "START THE INCIDENT",
    "DIFFICULTY",
    "CHAOS SETTING",
    "ACHIEVEMENTS",
    "READ THE PROPHECY",
    "LEAVE GRACEFULLY",
]

DIFFICULTY_LABELS = {
    1: "COZY",
    2: "NORMAL",
    3: "RUDE",
}

DIFFICULTY_RULES = {
    1: {"lives": 5, "speed": 0.85, "extra_hp": 0, "hazard": 0.7, "score": 0.8},
    2: {"lives": 3, "speed": 1.0, "extra_hp": 0, "hazard": 1.0, "score": 1.0},
    3: {"lives": 2, "speed": 1.25, "extra_hp": 1, "hazard": 1.7, "score": 1.4},
}

CHAOS_LABELS = {
    1: "POLITE",
    2: "UNWISE",
    3: "APOCALYPTIC",
}

FAKE_POWER_TYPES = [
    "pikmin",
    "rouxls",
    "dog",
    "confetti",
    "tiny_mode",
    "giant_ego",
    "reverse",
    "spamton_popup",
    "fountain",
    "world_revolving",
    "nubert",
    "battle_box",
    "prophecy",
    "kromer_rain"
]

ANGRY_POWER_TYPES = [
    "angry_pikmin",
    "angry_rouxls",
    "angry_dog",
    "angry_kromer",
]

TICKER_LINES = [
    "KRIS OPENED THE INVENTORY AND FOUND MORE SCREEN CLUTTER",
    "RALSEI WOULD LIKE EVERYONE TO CALM DOWN, BUT THIS ISN'T HAPPENING",
    "SUSIE SAYS THE GAME WAS BETTER BEFORE THE EXTRA STUFF SHOWED UP",
    "SPAMTON PRESENTS A LIMITED-TIME OFFER: LESS VISIBILITY, MORE KROMER",
    "NUBERT IS VERY HAPPY TO BE HERE AND VERY LARGE FOR SOME REASON",
]

MENU_MEMES = [
    "wow such paddle",
    "stonks but for bricks",
    "live lancer reaction",
    "this is fine",
    "press start to regret",
    "kris get the banana",
]

ANGRY_TICKER_LINES = [
    "WARNING: BONUS ITEM HAS BECOME COMBATIVE",
    "SYSTEM MESSAGE: RED TRIANGLE DETECTED, REGRET IMMINENT",
    "SUSIE REPORTS THE POWERUP IS NOW JUST MAD AT EVERYONE",
    "RALSEI WOULD PREFER YOU NOT TOUCH THE ANGERY ONE",
]

ACHIEVEMENTS = {
    "first_break": "First Brick Regret",
    "combo_5": "Five-Hit Questionable Skill",
    "angry_pickup": "Touched The Angery One",
    "level_2": "Still Here Somehow",
    "level_3": "Professional Block Annoyer",
    "victory": "Actually Won The Cursed Game",
    "hard_start": "Rude Mode Chosen On Purpose",
    "chaos_3": "Apocalyptic Taste",
}

# -----------------------------
# SCREEN SETUP
# -----------------------------
screen = turtle.Screen()
screen.title("Block Breaker: Deltaruined Edition")
screen.bgcolor("black")
screen.setup(width=SCREEN_WIDTH, height=SCREEN_HEIGHT)
screen.tracer(0)

# -----------------------------
# STATE
# -----------------------------
blocks_data = {}
game_state = {
    "running": True,
    "paused": False,
    "in_menu": True,
    "game_over": False,
    "victory": False,
    "score": 0,
    "lives": LIVES_START,
    "level": 1,
    "combo": 0,
    "best_combo": 0,
    "flavor_timer": 0,
    "controls_reversed": False,
    "ball_hidden_timer": 0,
    "paddle_mode_timer": 0,
    "current_paddle_mode": "normal",
    "dialogue_timer": 0,
    "world_revolving_timer": 0,
    "fountain_timer": 0,
    "spamton_timer": 0,
    "menu_glitch_timer": 0,
    "screen_tint_phase": 0,
    "nubert_timer": 0,
    "battle_box_timer": 0,
    "prophecy_timer": 0,
    "kromer_timer": 0,
    "ticker_timer": 0,
    "ticker_text": "",
    "angry_timer": 0,
    "menu_selection": 0,
    "difficulty": 2,
    "chaos_multiplier": 2,
    "menu_story_line": "WELCOME TO THE EXTRA MENU EDITION",
    "blocks_broken": 0,
    "angry_collected": 0,
    "achievements_unlocked": set(),
    "achievement_text": "",
    "achievement_timer": 0,
}

particles = []
blocks = []
falling_fake_powerups = []
screen_invaders = []
hazards = []

# -----------------------------
# HELPERS
# -----------------------------
def clamp(value, low, high):
    return max(low, min(high, value))

def flashy_text(writer, text, x, y, color="white", align="center", font=("Arial", 16, "bold")):
    writer.clear()
    writer.goto(x, y)
    writer.color(color)
    writer.write(text, align=align, font=font)

def random_color():
    return random.choice(BLOCK_COLORS)

def difficulty_rules():
    return DIFFICULTY_RULES[game_state["difficulty"]]

def difficulty_label():
    return DIFFICULTY_LABELS[game_state["difficulty"]]

def achievement_count_text():
    unlocked = len(game_state["achievements_unlocked"])
    return f"{unlocked}/{len(ACHIEVEMENTS)}"

def unlock_achievement(key):
    if key in game_state["achievements_unlocked"]:
        return
    if key not in ACHIEVEMENTS:
        return
    game_state["achievements_unlocked"].add(key)
    game_state["achievement_text"] = f"ACHIEVEMENT: {ACHIEVEMENTS[key]}"
    game_state["achievement_timer"] = 210
    game_state["ticker_text"] = game_state["achievement_text"]
    game_state["ticker_timer"] = max(game_state["ticker_timer"], 180)

def raise_turtle_items(t):
    canvas = getattr(screen, "cv", None)
    if canvas is None:
        return
    for item in getattr(t, "items", []):
        try:
            canvas.tag_raise(item)
        except turtle.TurtleGraphicsError:
            pass
        except Exception:
            pass

def set_turtle_shape_layer(t, direction):
    canvas = getattr(screen, "cv", None)
    if canvas is None:
        return
    shape_item = getattr(t, "_item", None)
    if shape_item is None:
        return
    items = shape_item if isinstance(shape_item, list) else [shape_item]
    for item in items:
        try:
            if direction == "raise":
                canvas.tag_raise(item)
            else:
                canvas.tag_lower(item)
        except turtle.TurtleGraphicsError:
            pass
        except Exception:
            pass

# -----------------------------
# MAIN OBJECTS
# -----------------------------
paddle = turtle.Turtle()
paddle.shape("square")
paddle.color("white")
paddle.shapesize(stretch_wid=1, stretch_len=5)
paddle.penup()
paddle.goto(0, -250)

paddle_glow = turtle.Turtle()
paddle_glow.shape("square")
paddle_glow.color("#4444ff")
paddle_glow.shapesize(stretch_wid=1.4, stretch_len=5.4)
paddle_glow.penup()
paddle_glow.goto(0, -252)

class GameTurtle(turtle.Turtle):
    dx: float = 0.0
    dy: float = 0.0

class BlockTurtle(turtle.Turtle):
    hp: int = 1
    base_color: str = ""

ball = GameTurtle()
ball.shape("circle")
ball.color("white")
ball.penup()
ball.goto(0, -200)
ball.dx = INITIAL_BALL_SPEED_X
ball.dy = INITIAL_BALL_SPEED_Y

orbiter = turtle.Turtle()
orbiter.shape("circle")
orbiter.color("#00f5d4")
orbiter.shapesize(stretch_wid=0.4, stretch_len=0.4)
orbiter.penup()

hud_writer = turtle.Turtle()
hud_writer.hideturtle()
hud_writer.penup()

message_writer = turtle.Turtle()
message_writer.hideturtle()
message_writer.penup()

flavor_writer = turtle.Turtle()
flavor_writer.hideturtle()
flavor_writer.penup()

combo_writer = turtle.Turtle()
combo_writer.hideturtle()
combo_writer.penup()

title_writer = turtle.Turtle()
title_writer.hideturtle()
title_writer.penup()

dialogue_writer = turtle.Turtle()
dialogue_writer.hideturtle()
dialogue_writer.penup()

chaos_writer = turtle.Turtle()
chaos_writer.hideturtle()
chaos_writer.penup()

fountain_overlay = turtle.Turtle()
fountain_overlay.hideturtle()
fountain_overlay.penup()

glitch_writer = turtle.Turtle()
glitch_writer.hideturtle()
glitch_writer.penup()

overlay_drawer = turtle.Turtle()
overlay_drawer.hideturtle()
overlay_drawer.penup()
overlay_drawer.speed(0)

ticker_writer = turtle.Turtle()
ticker_writer.hideturtle()
ticker_writer.penup()

prophecy_writer = turtle.Turtle()
prophecy_writer.hideturtle()
prophecy_writer.penup()

nubert_writer = turtle.Turtle()
nubert_writer.hideturtle()
nubert_writer.penup()

kromer_writer = turtle.Turtle()
kromer_writer.hideturtle()
kromer_writer.penup()

angry_writer = turtle.Turtle()
angry_writer.hideturtle()
angry_writer.penup()

achievement_writer = turtle.Turtle()
achievement_writer.hideturtle()
achievement_writer.penup()

menu_writer = turtle.Turtle()
menu_writer.hideturtle()
menu_writer.penup()

menu_hint_writer = turtle.Turtle()
menu_hint_writer.hideturtle()
menu_hint_writer.penup()

TEXT_TURTLES = [
    hud_writer,
    message_writer,
    flavor_writer,
    combo_writer,
    title_writer,
    dialogue_writer,
    chaos_writer,
    glitch_writer,
    ticker_writer,
    prophecy_writer,
    nubert_writer,
    kromer_writer,
    angry_writer,
    achievement_writer,
    menu_writer,
    menu_hint_writer,
]

def raise_text_layers():
    for writer in TEXT_TURTLES:
        raise_turtle_items(writer)
    for obj in screen_invaders:
        raise_turtle_items(obj["turtle"])

def push_gameplay_layers_back():
    for obj in blocks:
        set_turtle_shape_layer(obj, "lower")
    for obj in [paddle_glow, paddle, ball, orbiter]:
        set_turtle_shape_layer(obj, "lower")
    for collection in [particles, hazards, falling_fake_powerups]:
        for obj in collection:
            turtle_obj = obj["turtle"]
            set_turtle_shape_layer(turtle_obj, "lower")

def hide_gameplay_for_menu():
    for obj in blocks:
        obj.hideturtle()
    for collection in [particles, hazards, falling_fake_powerups]:
        for obj in collection:
            obj["turtle"].hideturtle()
    for obj in screen_invaders:
        obj["turtle"].clear()
    paddle.hideturtle()
    paddle_glow.hideturtle()
    ball.hideturtle()
    orbiter.hideturtle()

# -----------------------------
# PARTICLES
# -----------------------------
def spawn_particles(x, y, color, count=10):
    for _ in range(count):
        p = turtle.Turtle()
        p.hideturtle()
        p.shape("circle")
        p.color(color)
        p.shapesize(stretch_wid=0.2, stretch_len=0.2)
        p.penup()
        p.goto(x, y)
        p.showturtle()
        angle = random.uniform(0, 2 * math.pi)
        speed = random.uniform(1.5, 4.5)
        particles.append({
            "turtle": p,
            "dx": math.cos(angle) * speed,
            "dy": math.sin(angle) * speed,
            "life": random.randint(10, 24)
        })

def update_particles():
    for particle in particles[:]:
        t = particle["turtle"]
        t.goto(t.xcor() + particle["dx"], t.ycor() + particle["dy"])
        particle["dy"] -= 0.03
        particle["life"] -= 1
        if particle["life"] <= 0:
            t.hideturtle()
            particles.remove(particle)

# -----------------------------
# BLOCKS
# -----------------------------
def create_block(x, y, color, hp=1):
    block = turtle.Turtle()
    block.shape("square")
    block.penup()
    block.shapesize(stretch_wid=1.3, stretch_len=2.6)
    block.color(color)
    block.goto(x, y)
    blocks_data[id(block)] = {"hp": hp, "base_color": color}
    return block

def build_level(level_num=1):
    global blocks
    for b in blocks:
        b.hideturtle()
    blocks = []
    blocks_data.clear()
    for row in range(BLOCK_ROWS):
        for col in range(BLOCK_COLUMNS):
            x = BLOCK_START_X + col * BLOCK_SPACING_X
            y = BLOCK_START_Y - row * BLOCK_SPACING_Y
            hp = 1
            if level_num >= 2 and row < 2:
                hp = 2
            if level_num >= 3 and row == 0:
                hp = 3
            hp += difficulty_rules()["extra_hp"]
            color = BLOCK_COLORS[(row + col) % len(BLOCK_COLORS)]
            blocks.append(create_block(x, y, color, hp))

# -----------------------------
# HUD / TEXT
# -----------------------------
def draw_title():
    flashy_text(
        title_writer,
        "BLOCK BREAKER: DELTARUINED EDITION",
        0, 265,
        color="#00bbf9",
        font=("Arial", 18, "bold")
    )

def draw_main_menu():
    menu_writer.clear()
    menu_hint_writer.clear()
    hud_writer.clear()
    combo_writer.clear()
    flavor_writer.clear()
    chaos_writer.clear()
    glitch_writer.clear()
    fountain_overlay.clear()
    overlay_drawer.clear()
    ticker_writer.clear()
    prophecy_writer.clear()
    nubert_writer.clear()
    kromer_writer.clear()
    hide_gameplay_for_menu()
    push_gameplay_layers_back()

    menu_writer.goto(0, 212)
    menu_writer.color("#00bbf9")
    menu_writer.write("BLOCK BREAKER: EXTRA MENU EDITION", align="center", font=("Arial", 24, "bold"))

    menu_writer.goto(0, 174)
    menu_writer.color("#f1fa8c")
    menu_writer.write("This menu is more official than the rest of the game.", align="center", font=("Arial", 11, "italic"))

    for index, option in enumerate(MENU_OPTIONS):
        y = 112 - index * 34
        selected = game_state["menu_selection"] == index
        prefix = ">> " if selected else "   "
        label = option
        if option == "DIFFICULTY":
            label = f"{option}: {difficulty_label()}"
        if option == "CHAOS SETTING":
            label = f"{option}: {CHAOS_LABELS[game_state['chaos_multiplier']]}"
        if option == "ACHIEVEMENTS":
            label = f"{option}: {achievement_count_text()}"
        menu_writer.goto(0, y)
        menu_writer.color("#ffd60a" if selected else "#ced4da")
        menu_writer.write(prefix + label, align="center", font=("Arial", 15, "bold"))

    if MENU_OPTIONS[game_state["menu_selection"]] == "ACHIEVEMENTS":
        unlocked_names = [name for key, name in ACHIEVEMENTS.items() if key in game_state["achievements_unlocked"]]
        if not unlocked_names:
            unlocked_names = ["No achievements yet. Suspiciously clean."]
        achievement_lines = unlocked_names[:4]
        menu_writer.goto(0, -102)
        menu_writer.color("#caffbf")
        menu_writer.write(" | ".join(achievement_lines), align="center", font=("Arial", 9, "bold"))

    menu_hint_writer.goto(0, -142)
    menu_hint_writer.color("white")
    menu_hint_writer.write(game_state["menu_story_line"], align="center", font=("Arial", 11, "bold"))

    menu_hint_writer.goto(0, -196)
    menu_hint_writer.color("#a8dadc")
    menu_hint_writer.write(
        "UP/DOWN select, LEFT/RIGHT adjust settings, ENTER or SPACE activate, M returns here",
        align="center",
        font=("Arial", 10, "bold")
    )

    menu_hint_writer.goto(0, -236)
    menu_hint_writer.color(random.choice(["#ffafcc", "#bde0fe", "#d8b4fe", "#caffbf"]))
    menu_hint_writer.write(random.choice(DELTARUNE_LINES), align="center", font=("Arial", 10, "italic"))

    chaos_writer.goto(-300, 128)
    chaos_writer.color("#ffafcc")
    chaos_writer.write(random.choice(MENU_MEMES), align="left", font=("Arial", 12, "bold"))
    glitch_writer.goto(245, 126)
    glitch_writer.color("#bde0fe")
    glitch_writer.write(random.choice(MENU_MEMES), align="right", font=("Arial", 12, "bold"))
    ticker_writer.goto(0, -86)
    ticker_writer.color("#ffd166")
    ticker_writer.write("MEME OVERLAY ENABLED", align="center", font=("Arial", 12, "bold"))
    raise_text_layers()

def update_hud():
    hud_writer.clear()
    hud_writer.goto(-390, -285)
    hud_writer.color("white")
    reverse_text = "YES" if game_state["controls_reversed"] else "NO"
    wr_text = "YES" if game_state["world_revolving_timer"] > 0 else "NO"
    clutter_count = sum(
        1 for key in ["fountain_timer", "spamton_timer", "nubert_timer", "battle_box_timer", "prophecy_timer", "kromer_timer", "angry_timer"]
        if game_state[key] > 0
    )
    hud_writer.write(
        f"Score: {game_state['score']}   Lives: {game_state['lives']}   "
        f"Level: {game_state['level']}   Combo: {game_state['combo']}   "
        f"Best: {game_state['best_combo']}   Reverse: {reverse_text}   "
        f"Revolving: {wr_text}   Clutter: {clutter_count}   "
        f"Difficulty: {difficulty_label()}   Chaos: {CHAOS_LABELS[game_state['chaos_multiplier']]}   "
        f"Ach: {achievement_count_text()}",
        align="left",
        font=("Arial", 10, "bold")
    )

def show_message(text, color="white", y=0, size=18):
    flashy_text(message_writer, text, 0, y, color=color, font=("Arial", size, "bold"))

def clear_message():
    message_writer.clear()

def update_flavor_text():
    if game_state["flavor_timer"] <= 0:
        flavor_writer.clear()
        flavor_writer.goto(0, -20)
        flavor_writer.color(random.choice(["#aaaaaa", "#88ccff", "#ffaaaa", "#aaffaa", "#d8b4fe"]))
        flavor_writer.write(random.choice(DELTARUNE_LINES), align="center", font=("Arial", 11, "italic"))
        game_state["flavor_timer"] = random.randint(100, 220)
    else:
        game_state["flavor_timer"] -= 1

def show_combo_popup():
    combo_writer.clear()
    if game_state["combo"] >= 3:
        combo_writer.goto(0, 120)
        combo_writer.color("#ffd60a")
        combo_writer.write(f"{game_state['combo']} HIT COMBO!", align="center", font=("Arial", 20, "bold"))

def set_dialogue(text, color="white"):
    dialogue_writer.clear()
    dialogue_writer.goto(0, -245)
    dialogue_writer.color(color)
    dialogue_writer.write(text, align="center", font=("Arial", 10, "bold"))
    game_state["dialogue_timer"] = 180

def update_dialogue():
    if game_state["dialogue_timer"] > 0:
        game_state["dialogue_timer"] -= 1
    else:
        dialogue_writer.clear()

# -----------------------------
# SCREEN INVADERS
# -----------------------------
def add_screen_invader(text, x, y, dx, dy, color, size=14, life=220):
    t = turtle.Turtle()
    t.hideturtle()
    t.penup()
    screen_invaders.append({
        "turtle": t,
        "text": text,
        "x": x,
        "y": y,
        "dx": dx,
        "dy": dy,
        "color": color,
        "size": size,
        "life": life
    })

def update_screen_invaders():
    for obj in screen_invaders[:]:
        obj["life"] -= 1
        obj["x"] += obj["dx"]
        obj["y"] += obj["dy"]

        if obj["x"] > 360 or obj["x"] < -360:
            obj["dx"] *= -1
        if obj["y"] > 250 or obj["y"] < -250:
            obj["dy"] *= -1

        t = obj["turtle"]
        t.clear()
        t.goto(obj["x"], obj["y"])
        t.color(obj["color"])
        t.write(obj["text"], align="center", font=("Arial", obj["size"], "bold"))

        if obj["life"] <= 0:
            t.clear()
            screen_invaders.remove(obj)

def clear_screen_invaders():
    for obj in screen_invaders:
        obj["turtle"].clear()
    screen_invaders.clear()

# -----------------------------
# HAZARDS
# -----------------------------
def spawn_hazard():
    if len(hazards) >= 3:
        return
    t = turtle.Turtle()
    t.shape("square")
    t.penup()
    t.color(random.choice(["#ff4d6d", "#9b5de5", "#ffd60a"]))
    t.shapesize(stretch_wid=0.8, stretch_len=random.choice([2, 3, 4]))
    side = random.choice(["left", "right"])
    y = random.randint(-100, 180)
    if side == "left":
        x = -420
        dx = random.uniform(3, 5)
    else:
        x = 420
        dx = random.uniform(-5, -3)
    t.goto(x, y)
    hazards.append({"turtle": t, "dx": dx})

def update_hazards():
    for h in hazards[:]:
        t = h["turtle"]
        t.setx(t.xcor() + h["dx"])

        if t.distance(ball) < 22 and game_state["ball_hidden_timer"] <= 0:
            ball.dx *= -1
            ball.dy *= -1
            spawn_particles(ball.xcor(), ball.ycor(), "#ff4d6d", count=10)

        if t.distance(paddle) < 40:
            set_dialogue("SUSIE: HEY! WATCH IT!", "#ff7b7b")

        if abs(t.xcor()) > 450:
            t.hideturtle()
            hazards.remove(h)

def clear_hazards():
    for h in hazards:
        h["turtle"].hideturtle()
    hazards.clear()

# -----------------------------
# FAKE POWERUPS
# -----------------------------
def spawn_fake_powerup(x, y):
    powerup_chance = 0.10 + 0.08 * game_state["chaos_multiplier"]
    if random.random() < powerup_chance:
        power = turtle.Turtle()
        power.penup()
        power.shapesize(stretch_wid=0.8, stretch_len=0.8)
        angry_chance = 0.08 + 0.08 * game_state["chaos_multiplier"]
        if random.random() < angry_chance:
            power_type = random.choice(ANGRY_POWER_TYPES)
            power.shape("triangle")
            power.shapesize(stretch_wid=1.0, stretch_len=1.0)
        else:
            power_type = random.choice(FAKE_POWER_TYPES)
            power.shape("circle")
        color_map = {
            "pikmin": "#70e000",
            "rouxls": "#9b5de5",
            "dog": "white",
            "confetti": "#ff9e00",
            "tiny_mode": "#ff4d6d",
            "giant_ego": "#00bbf9",
            "reverse": "#ffd60a",
            "spamton_popup": "#ff00aa",
            "fountain": "#5a189a",
            "world_revolving": "#00f5d4",
            "nubert": "#8ac926",
            "battle_box": "#5dade2",
            "prophecy": "#f1fa8c",
            "kromer_rain": "#ffd60a",
            "angry_pikmin": "#ff4d6d",
            "angry_rouxls": "#ff006e",
            "angry_dog": "#ffccd5",
            "angry_kromer": "#ff5400",
        }
        power.color(color_map[power_type])
        power.goto(x, y)
        falling_fake_powerups.append({"turtle": power, "type": power_type, "dy": -2.2})

def activate_fake_powerup(power_type):
    global reverse_mercy_counter

    if power_type == "pikmin":
        show_message("PIKMIN HAVE ARRIVED", color="#70e000", y=40, size=20)
        set_dialogue("RALSEI: They seem... enthusiastic?", "#b5f7a5")
        for _ in range(5):
            add_screen_invader(
                text=random.choice(["PIKMIN", "leaf", "flower", "help"]),
                x=random.randint(-300, 300),
                y=random.randint(-120, 200),
                dx=random.choice([-2, -1, 1, 2]),
                dy=random.choice([-1, 1]),
                color=random.choice(["#70e000", "#a7f432", "#55cc55"]),
                size=random.randint(10, 16),
                life=random.randint(200, 320)
            )

    elif power_type == "rouxls":
        show_message("ROUXLS KAARD MODE", color="#9b5de5", y=40, size=20)
        set_dialogue("ROUXLS: BEHOLD MY STUPIDEST PUZZLE YET", "#d8b4fe")
        add_screen_invader("I AM THE DUKE OF PUZZLES!!!", 0, 80, 2, 0, "#9b5de5", size=18, life=260)
        add_screen_invader("[ NEEDLESS TEXT BOX ]", 0, 20, -2, 0, "white", size=14, life=260)

    elif power_type == "dog":
        show_message("DOG", color="white", y=40, size=24)
        set_dialogue("ANNNOYING DOG STOLE VISIBILITY", "white")
        game_state["ball_hidden_timer"] = 180
        add_screen_invader("annoying dog", ball.xcor(), ball.ycor(), 0, 0, "white", size=16, life=180)

    elif power_type == "confetti":
        show_message("CONFETTI INCIDENT", color="#ff9e00", y=40, size=20)
        set_dialogue("LANCER: PARTY MODE!!!", "#ffd166")
        for _ in range(80):
            spawn_particles(random.randint(-350, 350), random.randint(-100, 250), random_color(), count=1)

    elif power_type == "tiny_mode":
        show_message("PADDLE SHRINKS", color="#ff4d6d", y=40, size=20)
        set_dialogue("NOELLE: Oh no...", "#cfe8ff")
        paddle.shapesize(stretch_wid=1, stretch_len=3)
        paddle_glow.shapesize(stretch_wid=1.4, stretch_len=3.4)
        game_state["paddle_mode_timer"] = 300
        game_state["current_paddle_mode"] = "tiny"

    elif power_type == "giant_ego":
        show_message("GIANT EGO MODE", color="#00bbf9", y=40, size=20)
        set_dialogue("BERDLY: A fitting size for genius.", "#a7c7ff")
        paddle.shapesize(stretch_wid=1, stretch_len=7)
        paddle_glow.shapesize(stretch_wid=1.4, stretch_len=7.4)
        game_state["paddle_mode_timer"] = 300
        game_state["current_paddle_mode"] = "giant"

    elif power_type == "reverse":
        show_message("CONTROLS REVERSED", color="#ffd60a", y=40, size=20)
        set_dialogue("KRIS: ...great.", "#dddddd")
        game_state["controls_reversed"] = True
        add_screen_invader("LEFT IS RIGHT NOW", 0, 150, 2, 0, "#ffd60a", size=16, life=220)

    elif power_type == "spamton_popup":
        show_message("SPAMTON POPUP", color="#ff00aa", y=40, size=20)
        set_dialogue("SPAMTON: NOW'S YOUR CHANCE TO BE A [[Paddle]]", "#ff66cc")
        game_state["spamton_timer"] = 240
        for _ in range(4):
            add_screen_invader(
                text=random.choice(["BUY NOW", "[[Hyperlink Blocked]]", "BIG SHOT", "SALE"]),
                x=random.randint(-280, 280),
                y=random.randint(-60, 180),
                dx=random.choice([-2, -1, 1, 2]),
                dy=0,
                color="#ff00aa",
                size=random.randint(12, 18),
                life=240
            )

    elif power_type == "fountain":
        show_message("DARK FOUNTAIN OPENED", color="#5a189a", y=40, size=20)
        set_dialogue("RALSEI: That's... not supposed to be here.", "#cdb4ff")
        game_state["fountain_timer"] = 260

    elif power_type == "world_revolving":
        show_message("THE WORLD REVOLVING", color="#00f5d4", y=40, size=20)
        set_dialogue("JEVIL: I CAN DO ANYTHING!", "#9bf6ff")
        game_state["world_revolving_timer"] = 260

    elif power_type == "nubert":
        show_message("NUBERT WAVE", color="#8ac926", y=40, size=20)
        set_dialogue("NUBERT: Everybody loves me. Correct.", "#d9f99d")
        game_state["nubert_timer"] = 260
        for _ in range(7):
            add_screen_invader(
                text=random.choice(["NUBERT", "hi", "friend", ":)"]),
                x=random.randint(-320, 320),
                y=random.randint(-110, 210),
                dx=random.choice([-3, -2, 2, 3]),
                dy=random.choice([-1, 1]),
                color=random.choice(["#8ac926", "#b7ef7a", "#d9f99d"]),
                size=random.randint(12, 18),
                life=random.randint(180, 320)
            )

    elif power_type == "battle_box":
        show_message("BLUE ATTACK WINDOW", color="#5dade2", y=40, size=20)
        set_dialogue("SUSIE: Why is there a second game on top of this one?", "#bde0fe")
        game_state["battle_box_timer"] = 240

    elif power_type == "prophecy":
        show_message("PROPHECY CUTSCENE", color="#f1fa8c", y=40, size=20)
        set_dialogue("RALSEI: This feels narratively excessive.", "#f1fa8c")
        game_state["prophecy_timer"] = 220
        game_state["ticker_text"] = random.choice(TICKER_LINES)
        game_state["ticker_timer"] = 220

    elif power_type == "kromer_rain":
        show_message("KROMER STORM", color="#ffd60a", y=40, size=20)
        set_dialogue("SPAMTON: YOU HAVE WON [[Twenty]] FALLING PRICES", "#ffe066")
        game_state["kromer_timer"] = 260
        for _ in range(5):
            add_screen_invader(
                text=random.choice(["KROMER", "$$$", "DEAL", "1997"]),
                x=random.randint(-300, 300),
                y=random.randint(-50, 220),
                dx=random.choice([-2, -1, 1, 2]),
                dy=random.choice([-2, -1, 1]),
                color="#ffd60a",
                size=random.randint(12, 17),
                life=random.randint(160, 260)
            )

    elif power_type == "angry_pikmin":
        show_message("ANGERY PIKMIN SWARM", color="#ff4d6d", y=40, size=20)
        set_dialogue("SUSIE: THESE ONES LOOK PERSONALLY OFFENDED.", "#ffadad")
        game_state["angry_collected"] += 1
        unlock_achievement("angry_pickup")
        game_state["angry_timer"] = 260
        game_state["controls_reversed"] = True
        reverse_mercy_counter = 0
        for _ in range(9):
            add_screen_invader(
                text=random.choice(["ANGERY", "PIKMIN!!!", "leaf rage", ">:("]),
                x=random.randint(-320, 320),
                y=random.randint(-110, 210),
                dx=random.choice([-4, -3, 3, 4]),
                dy=random.choice([-2, -1, 1, 2]),
                color=random.choice(["#ff4d6d", "#ff758f", "#ff8fa3"]),
                size=random.randint(11, 18),
                life=random.randint(170, 280)
            )
        if len(hazards) < 2:
            spawn_hazard()

    elif power_type == "angry_rouxls":
        show_message("ANGERY ROUXLS MODE", color="#ff006e", y=40, size=20)
        set_dialogue("ROUXLS: THOUST HATH WON THE WORST BONUS.", "#ff70a6")
        game_state["angry_collected"] += 1
        unlock_achievement("angry_pickup")
        game_state["angry_timer"] = 280
        game_state["battle_box_timer"] = 300
        game_state["menu_glitch_timer"] = 120
        paddle.shapesize(stretch_wid=1, stretch_len=2.4)
        paddle_glow.shapesize(stretch_wid=1.4, stretch_len=2.8)
        game_state["paddle_mode_timer"] = 280
        game_state["current_paddle_mode"] = "tiny"
        add_screen_invader("INCORRECT BONUS ACQUIRED", 0, 105, 3, 0, "#ff006e", size=18, life=250)
        add_screen_invader("[ PUZZLE BOX OF SUFFERING ]", 0, 40, -3, 0, "white", size=14, life=250)

    elif power_type == "angry_dog":
        show_message("ANGERY DOG INCIDENT", color="#ffccd5", y=40, size=20)
        set_dialogue("NOELLE: Even the dog is upset now...", "#ffe5ec")
        game_state["angry_collected"] += 1
        unlock_achievement("angry_pickup")
        game_state["angry_timer"] = 300
        game_state["ball_hidden_timer"] = 260
        game_state["ticker_text"] = random.choice(ANGRY_TICKER_LINES)
        game_state["ticker_timer"] = 260
        add_screen_invader("ANGERY DOG", ball.xcor(), ball.ycor(), 0, 0, "#ffccd5", size=18, life=210)
        for _ in range(24):
            spawn_particles(random.randint(-350, 350), random.randint(-110, 250), "#ffadad", count=1)

    elif power_type == "angry_kromer":
        show_message("ANGERY KROMER STORM", color="#ff5400", y=40, size=20)
        set_dialogue("SPAMTON: THIS DEAL IS NOW HOSTILE!!!", "#ffb703")
        game_state["angry_collected"] += 1
        unlock_achievement("angry_pickup")
        game_state["angry_timer"] = 320
        game_state["spamton_timer"] = 300
        game_state["kromer_timer"] = 320
        game_state["ticker_text"] = random.choice(ANGRY_TICKER_LINES)
        game_state["ticker_timer"] = 320
        ball.dx = clamp(ball.dx * 1.18, -BALL_MAX_SPEED, BALL_MAX_SPEED)
        ball.dy = clamp(ball.dy * 1.18, -BALL_MAX_SPEED, BALL_MAX_SPEED)
        if len(hazards) < 3:
            spawn_hazard()
        for _ in range(6):
            add_screen_invader(
                text=random.choice(["ANGERY DEAL", "BAD KROMER", "!!!", "REFUND DENIED"]),
                x=random.randint(-300, 300),
                y=random.randint(-70, 220),
                dx=random.choice([-3, -2, 2, 3]),
                dy=random.choice([-2, -1, 1, 2]),
                color=random.choice(["#ff5400", "#ff8500", "#ffb703"]),
                size=random.randint(12, 18),
                life=random.randint(170, 280)
            )

def update_fake_powerups():
    for p in falling_fake_powerups[:]:
        t = p["turtle"]
        t.sety(t.ycor() + p["dy"])
        if t.ycor() < -290:
            t.hideturtle()
            falling_fake_powerups.remove(p)
            continue
        if t.distance(paddle) < 50:
            power_type = p["type"]
            t.hideturtle()
            falling_fake_powerups.remove(p)
            activate_fake_powerup(power_type)

def clear_falling_powerups():
    for p in falling_fake_powerups:
        p["turtle"].hideturtle()
    falling_fake_powerups.clear()

# -----------------------------
# TIMERS / EFFECTS
# -----------------------------
reverse_mercy_counter = 0
def update_timers():
    global reverse_mercy_counter

    if game_state["ball_hidden_timer"] > 0:
        game_state["ball_hidden_timer"] -= 1
        ball.hideturtle()
    else:
        ball.showturtle()

    if game_state["paddle_mode_timer"] > 0:
        game_state["paddle_mode_timer"] -= 1
    elif game_state["current_paddle_mode"] != "normal":
        paddle.shapesize(stretch_wid=1, stretch_len=5)
        paddle_glow.shapesize(stretch_wid=1.4, stretch_len=5.4)
        game_state["current_paddle_mode"] = "normal"

    if game_state["controls_reversed"]:
        reverse_mercy_counter += 1
        if reverse_mercy_counter > 320:
            game_state["controls_reversed"] = False
            reverse_mercy_counter = 0
            show_message("CONTROLS NORMAL AGAIN", color="#aaffaa", y=40, size=18)

    if game_state["world_revolving_timer"] > 0:
        game_state["world_revolving_timer"] -= 1

    if game_state["fountain_timer"] > 0:
        game_state["fountain_timer"] -= 1

    if game_state["spamton_timer"] > 0:
        game_state["spamton_timer"] -= 1

    if game_state["nubert_timer"] > 0:
        game_state["nubert_timer"] -= 1

    if game_state["battle_box_timer"] > 0:
        game_state["battle_box_timer"] -= 1

    if game_state["prophecy_timer"] > 0:
        game_state["prophecy_timer"] -= 1

    if game_state["kromer_timer"] > 0:
        game_state["kromer_timer"] -= 1

    if game_state["angry_timer"] > 0:
        game_state["angry_timer"] -= 1

    if game_state["achievement_timer"] > 0:
        game_state["achievement_timer"] -= 1
    else:
        game_state["achievement_text"] = ""

    if game_state["ticker_timer"] > 0:
        game_state["ticker_timer"] -= 1
    else:
        game_state["ticker_text"] = ""

# -----------------------------
# DELTA CHAOS VISUALS
# -----------------------------
def draw_fountain_overlay():
    fountain_overlay.clear()
    if game_state["fountain_timer"] <= 0:
        return
    for i in range(8):
        x = -340 + i * 90 + random.randint(-8, 8)
        fountain_overlay.goto(x, random.randint(-40, 220))
        fountain_overlay.color(random.choice(["#240046", "#5a189a", "#7b2cbf"]))
        fountain_overlay.write("|", align="center", font=("Arial", random.randint(20, 34), "bold"))

def draw_spamton_popups():
    glitch_writer.clear()
    if game_state["spamton_timer"] <= 0:
        return
    for _ in range(2):
        glitch_writer.goto(random.randint(-280, 280), random.randint(-120, 180))
        glitch_writer.color("#ff00aa")
        glitch_writer.write(random.choice(["SALE", "BIG SHOT", "[[DEAL]]", "CLICK"]), align="center", font=("Arial", 14, "bold"))

def draw_fake_menu_glitch():
    chaos_writer.clear()
    if random.random() < 0.004:
        game_state["menu_glitch_timer"] = 50
    if game_state["menu_glitch_timer"] > 0:
        game_state["menu_glitch_timer"] -= 1
        chaos_writer.goto(0, 0)
        chaos_writer.color("white")
        chaos_writer.write("FIGHT  ACT  ITEM  MERCY", align="center", font=("Arial", 18, "bold"))

def draw_battle_box_overlay():
    overlay_drawer.clear()
    if game_state["battle_box_timer"] <= 0:
        return

    pulse = math.sin(time.time() * 7) * 8
    left = -310 - pulse
    right = 310 + pulse
    top = 215 + pulse * 0.4
    bottom = -205 - pulse * 0.4

    overlay_drawer.color("#5dade2")
    overlay_drawer.pensize(4)
    overlay_drawer.penup()
    overlay_drawer.goto(left, bottom)
    overlay_drawer.pendown()
    for x, y in [(right, bottom), (right, top), (left, top), (left, bottom)]:
        overlay_drawer.goto(x, y)
    overlay_drawer.penup()

    for corner_x, corner_y in [(left, bottom), (right, bottom), (left, top), (right, top)]:
        overlay_drawer.goto(corner_x, corner_y)
        overlay_drawer.dot(14, random.choice(["#5dade2", "#a9def9", "#e0fbfc"]))

def draw_prophecy_overlay():
    prophecy_writer.clear()
    if game_state["prophecy_timer"] <= 0:
        return

    jitter_x = random.randint(-6, 6)
    jitter_y = random.randint(-4, 4)
    prophecy_writer.goto(jitter_x, 175 + jitter_y)
    prophecy_writer.color("#f1fa8c")
    prophecy_writer.write("THE UNNECESSARY LEGEND", align="center", font=("Arial", 22, "bold"))
    prophecy_writer.goto(-2 * jitter_x, -165)
    prophecy_writer.color("white")
    prophecy_writer.write(
        "A BALL. A PADDLE. A REGRETTABLE NUMBER OF OVERLAYS.",
        align="center",
        font=("Arial", 12, "bold")
    )

def draw_kromer_rain():
    kromer_writer.clear()
    if game_state["kromer_timer"] <= 0:
        return

    for i in range(8):
        x = -320 + i * 90 + random.randint(-15, 15)
        y = 260 - ((time.time() * 170 + i * 37) % 520)
        kromer_writer.goto(x, y)
        kromer_writer.color(random.choice(["#ffd60a", "#ffe066", "#fff3b0"]))
        kromer_writer.write(random.choice(["$$$", "KROMER", "DEAL"]), align="center", font=("Arial", 13, "bold"))

def draw_nubert_overlay():
    nubert_writer.clear()
    if game_state["nubert_timer"] <= 0:
        return

    for _ in range(2):
        nubert_writer.goto(random.randint(-260, 260), random.randint(-70, 180))
        nubert_writer.color(random.choice(["#8ac926", "#b7ef7a", "white"]))
        nubert_writer.write("NUBERT", align="center", font=("Arial", random.randint(11, 18), "bold"))

def draw_ticker():
    ticker_writer.clear()
    if game_state["ticker_timer"] <= 0 or not game_state["ticker_text"]:
        return

    offset = int((time.time() * 180) % 1300)
    ticker_writer.goto(500 - offset, -278)
    ticker_writer.color("#f8f9fa")
    ticker_writer.write(game_state["ticker_text"], align="left", font=("Arial", 10, "bold"))

def draw_angry_overlay():
    angry_writer.clear()
    if game_state["angry_timer"] <= 0:
        return

    angry_writer.goto(0, 150 + random.randint(-6, 6))
    angry_writer.color(random.choice(["#ff4d6d", "#ff006e", "#ff5400"]))
    angry_writer.write("ANGERY POWERUP ACTIVE", align="center", font=("Arial", 20, "bold"))

    angry_writer.goto(-290, -85)
    angry_writer.color("#ffb3c1")
    angry_writer.write(random.choice(["NOT A BONUS", "INCORRECT REWARD", "HOSTILE PICKUP"]), align="left", font=("Arial", 12, "bold"))

    angry_writer.goto(290, 205)
    angry_writer.color("#ffd6a5")
    angry_writer.write(random.choice([">:(", "VERY RUDE", "DO NOT TRUST"]), align="right", font=("Arial", 12, "bold"))

def draw_achievement_popup():
    achievement_writer.clear()
    if game_state["achievement_timer"] <= 0 or not game_state["achievement_text"]:
        return

    achievement_writer.goto(-360, 222)
    achievement_writer.color("#ffd60a")
    achievement_writer.write(game_state["achievement_text"], align="left", font=("Arial", 11, "bold"))

# -----------------------------
# GAME CONTROL
# -----------------------------
def reset_ball():
    ball.goto(0, -200)
    angle_pick = random.choice([-1, 1])
    speed = difficulty_rules()["speed"]
    ball.dx = INITIAL_BALL_SPEED_X * speed * angle_pick
    ball.dy = INITIAL_BALL_SPEED_Y * speed
    game_state["combo"] = 0

def reset_full_game():
    global reverse_mercy_counter

    game_state["running"] = True
    game_state["paused"] = False
    game_state["in_menu"] = False
    game_state["game_over"] = False
    game_state["victory"] = False
    game_state["score"] = 0
    game_state["lives"] = difficulty_rules()["lives"]
    game_state["level"] = 1
    game_state["combo"] = 0
    game_state["best_combo"] = 0
    game_state["flavor_timer"] = 0
    game_state["controls_reversed"] = False
    game_state["ball_hidden_timer"] = 0
    game_state["paddle_mode_timer"] = 0
    game_state["current_paddle_mode"] = "normal"
    game_state["dialogue_timer"] = 0
    game_state["world_revolving_timer"] = 0
    game_state["fountain_timer"] = 0
    game_state["spamton_timer"] = 0
    game_state["menu_glitch_timer"] = 0
    game_state["nubert_timer"] = 0
    game_state["battle_box_timer"] = 0
    game_state["prophecy_timer"] = 0
    game_state["kromer_timer"] = 0
    game_state["angry_timer"] = 0
    game_state["ticker_timer"] = 0
    game_state["ticker_text"] = ""
    game_state["blocks_broken"] = 0
    game_state["angry_collected"] = 0
    game_state["achievement_timer"] = 0
    game_state["achievement_text"] = ""
    game_state["menu_story_line"] = "WELCOME TO THE EXTRA MENU EDITION"
    reverse_mercy_counter = 0

    paddle.goto(0, -250)
    paddle.shapesize(stretch_wid=1, stretch_len=5)
    paddle_glow.goto(0, -252)
    paddle_glow.shapesize(stretch_wid=1.4, stretch_len=5.4)

    clear_screen_invaders()
    clear_falling_powerups()
    clear_hazards()

    chaos_writer.clear()
    glitch_writer.clear()
    dialogue_writer.clear()
    fountain_overlay.clear()
    overlay_drawer.clear()
    ticker_writer.clear()
    prophecy_writer.clear()
    nubert_writer.clear()
    kromer_writer.clear()
    angry_writer.clear()
    achievement_writer.clear()
    menu_writer.clear()
    menu_hint_writer.clear()
    clear_message()
    combo_writer.clear()

    paddle.showturtle()
    paddle_glow.showturtle()
    ball.showturtle()
    orbiter.showturtle()

    reset_ball()
    build_level(game_state["level"])
    draw_title()
    update_hud()
    if game_state["difficulty"] == 3:
        unlock_achievement("hard_start")
    if game_state["chaos_multiplier"] == 3:
        unlock_achievement("chaos_3")

def menu_move_up():
    if not game_state["in_menu"]:
        return
    game_state["menu_selection"] = (game_state["menu_selection"] - 1) % len(MENU_OPTIONS)
    game_state["menu_story_line"] = f"CURSOR MOVED TO: {MENU_OPTIONS[game_state['menu_selection']]}"

def menu_move_down():
    if not game_state["in_menu"]:
        return
    game_state["menu_selection"] = (game_state["menu_selection"] + 1) % len(MENU_OPTIONS)
    game_state["menu_story_line"] = f"NOW HOVERING OVER: {MENU_OPTIONS[game_state['menu_selection']]}"

def menu_adjust_current(direction):
    if not game_state["in_menu"]:
        return
    selected = MENU_OPTIONS[game_state["menu_selection"]]
    if selected == "DIFFICULTY":
        game_state["difficulty"] = int(clamp(game_state["difficulty"] + direction, 1, 3))
        game_state["menu_story_line"] = f"DIFFICULTY SET TO {difficulty_label()}"
        if game_state["difficulty"] == 3:
            unlock_achievement("hard_start")
    elif selected == "CHAOS SETTING":
        game_state["chaos_multiplier"] = int(clamp(game_state["chaos_multiplier"] + direction, 1, 3))
        game_state["menu_story_line"] = f"CHAOS REVISED TO {CHAOS_LABELS[game_state['chaos_multiplier']]}"
        game_state["menu_glitch_timer"] = 18
        if game_state["chaos_multiplier"] == 3:
            unlock_achievement("chaos_3")

def activate_menu_option():
    if not game_state["in_menu"]:
        return

    selection = MENU_OPTIONS[game_state["menu_selection"]]
    if selection == "START THE INCIDENT":
        reset_full_game()
        show_message("BEGIN", color="#70e000", y=0, size=24)
        set_dialogue("KRIS: Here we go again.", "#dddddd")
    elif selection == "DIFFICULTY":
        menu_adjust_current(1)
    elif selection == "CHAOS SETTING":
        menu_adjust_current(1)
    elif selection == "ACHIEVEMENTS":
        game_state["menu_story_line"] = f"ACHIEVEMENTS UNLOCKED: {achievement_count_text()}"
    elif selection == "READ THE PROPHECY":
        game_state["menu_story_line"] = random.choice([
            "THE HERO SHALL DEFEAT THE BRICKS, BUT NOT THE POPUPS.",
            "THREE LIVES. MANY PROBLEMS. EVEN MORE TEXT.",
            "ONE BALL WILL BE REAL. PROBABLY.",
            "THE MENU KNOWS WHAT YOU DID TO THE CLEAN VERSION.",
        ])
    elif selection == "LEAVE GRACEFULLY":
        game_state["running"] = False
        try:
            screen.bye()
        except turtle.Terminator:
            pass

def trigger_angry_powerup():
    if game_state["in_menu"] or game_state["paused"] or game_state["game_over"] or game_state["victory"]:
        return
    activate_fake_powerup(random.choice(ANGRY_POWER_TYPES))

def open_main_menu():
    game_state["in_menu"] = True
    game_state["paused"] = False
    clear_message()
    set_dialogue("RALSEI: Welcome back to menu space.", "#b5f7a5")
    game_state["menu_story_line"] = "THE MENU HAS RECLAIMED THE TIMELINE"
    hide_gameplay_for_menu()

def toggle_pause():
    if game_state["in_menu"]:
        activate_menu_option()
        return
    if not game_state["game_over"] and not game_state["victory"]:
        game_state["paused"] = not game_state["paused"]
        if game_state["paused"]:
            show_message("PAUSED", color="#ffd60a", y=0, size=24)
        else:
            clear_message()

def restart_game():
    reset_full_game()
    open_main_menu()

# -----------------------------
# CONTROLS
# -----------------------------
def move_left():
    if game_state["in_menu"]:
        menu_adjust_current(-1)
        return
    if game_state["paused"] or game_state["game_over"] or game_state["victory"]:
        return
    direction = -1
    if game_state["controls_reversed"]:
        direction = 1
    x = paddle.xcor() + direction * PADDLE_SPEED
    x = clamp(x, -PADDLE_LIMIT, PADDLE_LIMIT)
    paddle.setx(x)
    paddle_glow.setx(x)

def move_right():
    if game_state["in_menu"]:
        menu_adjust_current(1)
        return
    if game_state["paused"] or game_state["game_over"] or game_state["victory"]:
        return
    direction = 1
    if game_state["controls_reversed"]:
        direction = -1
    x = paddle.xcor() + direction * PADDLE_SPEED
    x = clamp(x, -PADDLE_LIMIT, PADDLE_LIMIT)
    paddle.setx(x)
    paddle_glow.setx(x)

screen.listen()
screen.onkeypress(move_left, "Left")
screen.onkeypress(move_right, "Right")
screen.onkeypress(menu_move_up, "Up")
screen.onkeypress(menu_move_down, "Down")
screen.onkeypress(activate_menu_option, "Return")
screen.onkeypress(toggle_pause, "space")
screen.onkeypress(restart_game, "r")
screen.onkeypress(open_main_menu, "m")
screen.onkeypress(trigger_angry_powerup, "g")

# -----------------------------
# COLLISIONS
# -----------------------------
def bounce_from_paddle():
    offset = (ball.xcor() - paddle.xcor()) / 50
    ball.dy = abs(ball.dy)
    ball.dx += offset * 1.2
    ball.dx = clamp(ball.dx, -BALL_MAX_SPEED, BALL_MAX_SPEED)
    ball.dy = clamp(ball.dy + 0.1, -BALL_MAX_SPEED, BALL_MAX_SPEED)
    spawn_particles(ball.xcor(), ball.ycor(), "#ffffff", count=8)

def damage_block(block):
    block_id = id(block)
    blocks_data[block_id]["hp"] -= 1
    if blocks_data[block_id]["hp"] <= 0:
        spawn_particles(block.xcor(), block.ycor(), blocks_data[block_id]["base_color"], count=12)
        spawn_fake_powerup(block.xcor(), block.ycor())
        block.hideturtle()
        game_state["score"] += int(100 * difficulty_rules()["score"])
        game_state["combo"] += 1
        game_state["blocks_broken"] += 1
        game_state["best_combo"] = max(game_state["best_combo"], game_state["combo"])
        unlock_achievement("first_break")
        if game_state["combo"] >= 5:
            unlock_achievement("combo_5")
        if random.random() < 0.12 * difficulty_rules()["hazard"]:
            spawn_hazard()
    else:
        if blocks_data[block_id]["hp"] == 2:
            block.color("gray")
        elif blocks_data[block_id]["hp"] == 1:
            block.color("#dddddd")
        game_state["score"] += int(35 * difficulty_rules()["score"])
        game_state["combo"] += 1
        if game_state["combo"] >= 5:
            unlock_achievement("combo_5")

def active_blocks_remaining():
    return sum(1 for b in blocks if b.isvisible())

# -----------------------------
# ORBITER / REVOLVING EFFECT
# -----------------------------
orb_angle = 0
def update_orbiter():
    global orb_angle
    orb_angle += 0.18
    radius = 10
    if game_state["world_revolving_timer"] > 0:
        radius = 22
        orb_angle += 0.35
    orbiter.goto(
        ball.xcor() + math.cos(orb_angle) * radius,
        ball.ycor() + math.sin(orb_angle) * radius
    )

def apply_world_revolving_ball():
    if game_state["world_revolving_timer"] > 0:
        wobble = math.sin(time.time() * 8) * 0.18
        ball.dx += random.uniform(-wobble, wobble)
        ball.dy += random.uniform(-wobble, wobble)
        ball.dx = clamp(ball.dx, -BALL_MAX_SPEED, BALL_MAX_SPEED)
        ball.dy = clamp(ball.dy, -BALL_MAX_SPEED, BALL_MAX_SPEED)

# -----------------------------
# LEVELS
# -----------------------------
def next_level():
    game_state["level"] += 1
    if game_state["level"] > 3:
        game_state["victory"] = True
        unlock_achievement("victory")
        show_message("YOU WIN! Press R to restart", color="#70e000", y=0, size=22)
        set_dialogue("QUEEN: A WINNER IS YOU LOL", "#a0c4ff")
        return

    if game_state["level"] == 2:
        unlock_achievement("level_2")
    if game_state["level"] == 3:
        unlock_achievement("level_3")

    show_message(f"LEVEL {game_state['level']}!", color="#00f5d4", y=0, size=22)
    set_dialogue(random.choice(DELTARUNE_LINES), random.choice(["white", "#ffd166", "#b5f7a5", "#d8b4fe"]))
    screen.update()
    time.sleep(0.8)
    clear_message()
    clear_falling_powerups()
    clear_screen_invaders()
    clear_hazards()
    overlay_drawer.clear()
    ticker_writer.clear()
    prophecy_writer.clear()
    nubert_writer.clear()
    kromer_writer.clear()
    angry_writer.clear()
    achievement_writer.clear()
    reset_ball()
    build_level(game_state["level"])

# -----------------------------
# START
# -----------------------------
reset_full_game()
open_main_menu()

# -----------------------------
# MAIN LOOP
# -----------------------------
try:
    while game_state["running"]:
        screen.update()
        time.sleep(FRAME_DELAY)

        draw_title()
        update_hud()
        update_flavor_text()
        update_dialogue()
        update_particles()
        update_fake_powerups()
        update_screen_invaders()
        update_hazards()
        update_timers()
        draw_fountain_overlay()
        draw_spamton_popups()
        draw_fake_menu_glitch()
        draw_battle_box_overlay()
        draw_prophecy_overlay()
        draw_kromer_rain()
        draw_nubert_overlay()
        draw_ticker()
        draw_angry_overlay()
        draw_achievement_popup()
        raise_text_layers()

        if game_state["in_menu"]:
            draw_main_menu()
            continue

        if game_state["ball_hidden_timer"] <= 0:
            update_orbiter()
            orbiter.showturtle()
        else:
            orbiter.hideturtle()

        if game_state["paused"] or game_state["game_over"] or game_state["victory"]:
            continue

        paddle_glow.goto(paddle.xcor(), paddle.ycor() - 2)

        apply_world_revolving_ball()

        ball.setx(ball.xcor() + ball.dx)
        ball.sety(ball.ycor() + ball.dy)

        # Wall collisions
        if ball.xcor() > HALF_W - 10:
            ball.setx(HALF_W - 10)
            ball.dx *= -1
            spawn_particles(ball.xcor(), ball.ycor(), "#00bbf9", count=5)

        if ball.xcor() < -HALF_W + 10:
            ball.setx(-HALF_W + 10)
            ball.dx *= -1
            spawn_particles(ball.xcor(), ball.ycor(), "#00bbf9", count=5)

        if ball.ycor() > HALF_H - 10:
            ball.sety(HALF_H - 10)
            ball.dy *= -1
            spawn_particles(ball.xcor(), ball.ycor(), "#9b5de5", count=5)

        # Fountain effect slightly tugs the ball upward
        if game_state["fountain_timer"] > 0:
            ball.dy += 0.02
            ball.dy = clamp(ball.dy, -BALL_MAX_SPEED, BALL_MAX_SPEED)

        # Lose life
        if ball.ycor() < -HALF_H:
            game_state["lives"] -= 1
            game_state["combo"] = 0
            show_combo_popup()

            if game_state["lives"] <= 0:
                game_state["game_over"] = True
                show_message("GAME OVER - Press R to restart", color="#ff4d6d", y=0, size=22)
                set_dialogue("SUSIE: WELL. THAT HAPPENED.", "#ff7b7b")
            else:
                show_message("BALL INCIDENT", color="#ff9e00", y=0, size=18)
                set_dialogue(random.choice(DELTARUNE_LINES), random.choice(["white", "#ffd166", "#b5f7a5"]))
                screen.update()
                time.sleep(0.7)
                clear_message()
                reset_ball()

        # Paddle collision
        paddle_half_width = paddle.shapesize()[1] * 10
        if (
            ball.ycor() > paddle.ycor() - 10 and
            ball.ycor() < paddle.ycor() + 18 and
            paddle.xcor() - paddle_half_width < ball.xcor() < paddle.xcor() + paddle_half_width and
            ball.dy < 0
        ):
            bounce_from_paddle()

        # Block collision
        for block in blocks:
            if block.isvisible() and ball.distance(block) < 34:
                damage_block(block)

                x_diff = abs(ball.xcor() - block.xcor())
                y_diff = abs(ball.ycor() - block.ycor())

                if x_diff > y_diff:
                    ball.dx *= -1
                else:
                    ball.dy *= -1

                if abs(ball.dx) < BALL_MAX_SPEED:
                    ball.dx *= 1.01
                if abs(ball.dy) < BALL_MAX_SPEED:
                    ball.dy *= 1.01

                if random.random() < 0.15:
                    set_dialogue(random.choice(DELTARUNE_LINES), random.choice(["white", "#ffafcc", "#bde0fe", "#d8b4fe"]))

                show_combo_popup()
                break

        # Slight combo decay
        if random.random() < 0.003 and game_state["combo"] > 0:
            game_state["combo"] -= 1
            show_combo_popup()

        # Random small hazard chance during intense phases
        hazard_chance = (0.001 + 0.001 * game_state["chaos_multiplier"]) * difficulty_rules()["hazard"]
        if random.random() < hazard_chance + (0.002 if game_state["world_revolving_timer"] > 0 else 0):
            spawn_hazard()

        if active_blocks_remaining() == 0 and not game_state["victory"]:
            next_level()

        raise_text_layers()

except turtle.Terminator:
    print("Game window closed.")
except Exception as e:
    print(f"Unexpected error: {e}")
finally:
    try:
        turtle.done()
    except:
        pass
