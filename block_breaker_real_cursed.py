import json
import math
import random
import sys
from array import array
from dataclasses import dataclass
from pathlib import Path

try:
    import pygame
except ModuleNotFoundError:
    print("pygame is not installed for this Python.")
    print()
    print("Use Python 3.13 for this version:")
    print()
    print("    py -3.13 -m pip install pygame")
    print("    py -3.13 block_breaker_real_cursed.py")
    print()
    print("Python 3.14 may try to build pygame from source and fail with a huge error.")
    raise SystemExit(1)


WIDTH = 960
HEIGHT = 640
FPS = 60

BASE_DIR = Path(__file__).resolve().parent
SAVE_PATH = BASE_DIR / "save_data.json"
ASSET_DIR = BASE_DIR / "assets"

BLOCK_ROWS = 6
BLOCK_COLS = 11
BLOCK_W = 72
BLOCK_H = 24
BLOCK_GAP = 8
BLOCK_TOP = 82

PADDLE_W = 126
PADDLE_H = 16
PADDLE_Y = HEIGHT - 62
BALL_SIZE = 12

COLORS = {
    "bg": (8, 9, 14),
    "panel": (17, 22, 32),
    "white": (244, 247, 255),
    "muted": (158, 169, 188),
    "cyan": (0, 187, 249),
    "yellow": (255, 214, 10),
    "green": (112, 224, 0),
    "red": (255, 77, 109),
    "pink": (255, 0, 170),
    "purple": (155, 93, 229),
    "orange": (255, 158, 0),
    "blue": (93, 173, 226),
}

BLOCK_COLORS = [
    (255, 77, 109),
    (255, 158, 0),
    (255, 214, 10),
    (112, 224, 0),
    (0, 187, 249),
    (155, 93, 229),
    (241, 91, 181),
    (0, 245, 212),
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
    "QUEEN: LOL",
]

MENU_OPTIONS = [
    "START THE INCIDENT",
    "MAP",
    "SHOP",
    "DIFFICULTY",
    "CHAOS SETTING",
    "SETTINGS",
    "ACHIEVEMENTS",
    "READ THE PROPHECY",
    "LEAVE GRACEFULLY",
]

SETTINGS_OPTIONS = [
    "RTX",
    "SOUND",
    "VOLUME",
    "TWO PLAYER",
    "BACK",
]

MINIGAME_OPTIONS = [
    "STONKS MARKET",
    "REACTION BAR",
    "MEME SLOTS",
    "BACK",
]

DIFFICULTY_LABELS = {0: "COZY", 1: "NORMAL", 2: "RUDE"}
DIFFICULTY_RULES = {
    0: {"lives": 5, "speed": 0.86, "extra_hp": 0, "hazard": 0.65, "score": 0.8},
    1: {"lives": 3, "speed": 1.0, "extra_hp": 0, "hazard": 1.0, "score": 1.0},
    2: {"lives": 2, "speed": 1.22, "extra_hp": 1, "hazard": 1.65, "score": 1.45},
}

CHAOS_LABELS = {0: "POLITE", 1: "UNWISE", 2: "APOCALYPTIC"}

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
    "kromer_rain",
]

ANGRY_POWER_TYPES = [
    "angry_pikmin",
    "angry_rouxls",
    "angry_dog",
    "angry_kromer",
]

POWER_COLORS = {
    "pikmin": (112, 224, 0),
    "rouxls": (155, 93, 229),
    "dog": (255, 255, 255),
    "confetti": (255, 158, 0),
    "tiny_mode": (255, 77, 109),
    "giant_ego": (0, 187, 249),
    "reverse": (255, 214, 10),
    "spamton_popup": (255, 0, 170),
    "fountain": (90, 24, 154),
    "world_revolving": (0, 245, 212),
    "nubert": (138, 201, 38),
    "battle_box": (93, 173, 226),
    "prophecy": (241, 250, 140),
    "kromer_rain": (255, 214, 10),
    "angry_pikmin": (255, 77, 109),
    "angry_rouxls": (255, 0, 110),
    "angry_dog": (255, 204, 213),
    "angry_kromer": (255, 84, 0),
}

MENU_MEMES = [
    "wow such paddle",
    "stonks but for bricks",
    "live lancer reaction",
    "this is fine",
    "press start to regret",
    "kris get the banana",
]

ACHIEVEMENTS = {
    "first_break": "First Brick Regret",
    "combo_5": "Five-Hit Questionable Skill",
    "angry_pickup": "Touched The Angery One",
    "level_2": "Still Here Somehow",
    "level_3": "Professional Block Annoyer",
    "victory": "Actually Won The Cursed Game",
    "rude_start": "Rude Mode Chosen On Purpose",
    "chaos_3": "Apocalyptic Taste",
    "three_hazards": "Traffic Problem",
    "score_5000": "Number Went Up",
    "first_relic": "Suspicious Trinket Owner",
    "story_choice": "Chose Your Own Problem",
    "rpg_level_3": "Paddle With Character Growth",
    "map_fight": "Read The Map, Fought Anyway",
    "enemy_defeat": "Enemy Became Rectangle History",
    "two_player": "Shared The Blame",
    "rtx_on": "RTX Is Definitely Real",
    "stonks_profit": "Market Wizard Somehow",
    "reaction_win": "Actually Pressed It Correctly",
    "slot_jackpot": "Three Bad Ideas Aligned",
    "first_coin": "Capitalism Tutorial",
    "first_purchase": "Bought A Problem",
    "two_equipped": "Cup-ish Build Online",
    "outmaway_sighting": "Outta The Paddle Way",
    "ice_kicked": "Received One Cold Opinion",
    "natural_enemies": "Tiny Ecology Happened",
    "computer_owner": "Logged Onto Trouble",
}

SHOP_ITEMS = [
    {
        "key": "jumbo_handle",
        "name": "Jumbo Handle",
        "cost": 35,
        "sprite": "PADDLE",
        "desc": "Equip: paddle starts wider, because skill is optional.",
    },
    {
        "key": "golden_coupon",
        "name": "Golden Coupon",
        "cost": 45,
        "sprite": "COIN",
        "desc": "Equip: earn extra coins from blocks and minigames.",
    },
    {
        "key": "safety_feather",
        "name": "Safety Feather",
        "cost": 55,
        "sprite": "WING",
        "desc": "Equip: the first missed ball each run gets forgiven.",
    },
    {
        "key": "sidekick_sprite",
        "name": "Tiny Sidekick",
        "cost": 70,
        "sprite": "BUDDY",
        "desc": "Equip: a tiny helper sprite catches low balls sometimes.",
    },
    {
        "key": "hot_sauce_ball",
        "name": "Hot Sauce Ball",
        "cost": 60,
        "sprite": "FIRE",
        "desc": "Equip: more score and enemy damage, but the ball gets spicy.",
    },
    {
        "key": "cursed_computer",
        "name": "Questionable Computer",
        "cost": 120,
        "sprite": "COMPUTER",
        "type": "unlock",
        "desc": "Unlock: adds the WEBSITE menu option with online-ish minigames.",
    },
]

SHOP_BY_KEY = {item["key"]: item for item in SHOP_ITEMS}

MAP_NODES = [
    {"name": "Tutorial Swamp", "enemy": "Brick Goblin", "hp": 42, "line": "The smallest enemy has unionized the blocks."},
    {"name": "Kromer Mall", "enemy": "Coupon Mimic", "hp": 58, "line": "Every sale is final and aggressive."},
    {"name": "Puzzle Tollbooth", "enemy": "Rouxls Roadblock", "hp": 70, "line": "A puzzle enemy has chosen litigation."},
    {"name": "Dark Parking Lot", "enemy": "Angery Sedan", "hp": 82, "line": "It has hazards and absolutely no insurance."},
    {"name": "Final-ish Castle", "enemy": "The Brick That Learned Plot", "hp": 110, "line": "The plot now has a health bar."},
]

RELICS = {
    "wide_paddle": ("Heroic Grip Tape", "Paddle stays a little wider."),
    "score_charm": ("Questionable Coupon", "Score rewards are bigger."),
    "power_magnet": ("Bad Idea Magnet", "More fake and angry powerups appear."),
    "safety_pin": ("Safety Pin Of Cowardice", "Gain one life immediately."),
    "slow_ball": ("Tiny Brakes", "Ball slows down a little."),
}

STORY_BEATS = [
    {
        "title": "The Block Court Convenes",
        "body": "The remaining bricks demand legal representation. The paddle is accused of repeated rectangle crimes.",
        "choices": [
            ("Plead Not Guilty", "wide_paddle", "The court grants you a wider paddle out of confusion."),
            ("Bribe The Judge With Kromer", "score_charm", "The score counter becomes easier to impress."),
            ("Object Very Loudly", "power_magnet", "The powerups become more interested in you. This is mixed news."),
        ],
    },
    {
        "title": "A Fork In The Dark Fountain",
        "body": "Three paths open in the menu-space between levels. One smells like safety. One smells like profit. One smells like terrible design.",
        "choices": [
            ("Take The Safety Hallway", "safety_pin", "You find an extra life taped to a warning sign."),
            ("Take The Coupon Hallway", "score_charm", "The score counter signs a strange contract."),
            ("Take The Bad Hallway", "power_magnet", "The angery powerups learn your name."),
        ],
    },
    {
        "title": "The Ball Asks For Character Development",
        "body": "The ball has become self-aware enough to request a build path. This is worrying, but useful.",
        "choices": [
            ("Teach Patience", "slow_ball", "The ball slows down. Slightly. It resents this."),
            ("Teach Confidence", "wide_paddle", "The paddle grows into the role."),
            ("Teach Capitalism", "score_charm", "Numbers go up with more conviction."),
        ],
    },
]


@dataclass
class Block:
    rect: pygame.Rect
    color: tuple[int, int, int]
    hp: int
    max_hp: int


@dataclass
class FallingPower:
    rect: pygame.Rect
    kind: str
    angry: bool
    speed: float


@dataclass
class Particle:
    x: float
    y: float
    dx: float
    dy: float
    life: int
    color: tuple[int, int, int]


@dataclass
class InvaderText:
    text: str
    x: float
    y: float
    dx: float
    dy: float
    life: int
    color: tuple[int, int, int]
    size: int


@dataclass
class Hazard:
    rect: pygame.Rect
    dx: float
    color: tuple[int, int, int]


@dataclass
class KickerEnemy:
    rect: pygame.Rect
    dx: float
    kick_timer: int
    panic_timer: int
    stationary: bool
    hp: int = 3


@dataclass
class IcyBlock:
    rect: pygame.Rect
    dx: float
    life: int
    spin: float


@dataclass
class StoryChoice:
    label: str
    relic: str
    result: str


def make_tone(freq, ms=90, volume=0.35):
    sample_rate = 44100
    sample_count = int(sample_rate * ms / 1000)
    samples = array("h")
    fade = max(1, sample_count // 8)
    for i in range(sample_count):
        env = 1.0
        if i < fade:
            env = i / fade
        elif i > sample_count - fade:
            env = max(0.0, (sample_count - i) / fade)
        wave = math.sin(2 * math.pi * freq * i / sample_rate)
        samples.append(int(32767 * volume * env * wave))
    return pygame.mixer.Sound(buffer=samples.tobytes())


class Game:
    def __init__(self, smoke_test=False):
        pygame.mixer.pre_init(44100, -16, 1, 512)
        pygame.init()
        flags = 0 if smoke_test else pygame.RESIZABLE
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT), flags)
        pygame.display.set_caption("Block Breaker: Real Cursed Edition")
        self.clock = pygame.time.Clock()
        self.fonts = {
            "tiny": pygame.font.SysFont("consolas", 14, bold=True),
            "small": pygame.font.SysFont("consolas", 16, bold=True),
            "normal": pygame.font.SysFont("consolas", 20, bold=True),
            "big": pygame.font.SysFont("consolas", 30, bold=True),
            "huge": pygame.font.SysFont("consolas", 44, bold=True),
        }
        self.running = True
        self.in_menu = True
        self.in_settings = False
        self.in_map = False
        self.in_minigames = False
        self.in_shop = False
        self.in_story_choice = False
        self.paused = False
        self.game_over = False
        self.victory = False
        self.menu_selection = 0
        self.settings_selection = 0
        self.map_selection = 0
        self.minigame_selection = 0
        self.shop_selection = 0
        self.active_minigame = None
        self.difficulty = 1
        self.chaos = 1
        self.rtx_on = False
        self.sound_on = True
        self.volume = 0.55
        self.two_player = False
        self.menu_story = "WELCOME TO A REALER, WORSE VERSION"
        self.achievements = set()
        self.achievement_text = ""
        self.achievement_timer = 0
        self.money = 0
        self.owned_upgrades = set()
        self.equipped_upgrades = []
        self.guard_ready = False
        self.sidekick = pygame.Rect(WIDTH // 2 - 28, PADDLE_Y - 92, 56, 10)
        self.sidekick_timer = 0
        self.player_level = 1
        self.xp = 0
        self.next_xp = 22
        self.relics = []
        self.story_title = ""
        self.story_body = ""
        self.story_choices = []
        self.visited_nodes = set()
        self.enemy_name = "Narrative Brickpile"
        self.enemy_hp = 48
        self.enemy_max_hp = 48
        self.enemy_line = "It has no lore yet, which makes it dangerous."
        self.stonk_cash = 100
        self.stonk_shares = 0
        self.stonk_price = 20
        self.stonk_history = [20]
        self.stonk_timer = 0
        self.stonk_round = 0
        self.reaction_pos = 0.0
        self.reaction_dir = 1
        self.reaction_result = ""
        self.slot_reels = ["BALL", "BRICK", "KROMER"]
        self.slot_final_reels = ["BALL", "BRICK", "KROMER"]
        self.slot_spinning = 0
        self.slot_result = ""
        self.dialogue = "RALSEI: It has real rectangles now."
        self.dialogue_timer = 240
        self.message = ""
        self.message_timer = 0
        self.ticker = ""
        self.ticker_timer = 0
        self.flavor_timer = 0
        self.flavor = random.choice(DELTARUNE_LINES)
        self.effects = {}
        self.particles = []
        self.invaders = []
        self.hazards = []
        self.falling = []
        self.kicker_enemies = []
        self.icy_blocks = []
        self.blocks = []
        self.sounds = {}
        self.audio_ready = False
        self.load_save_data()
        self.init_audio()
        self.reset_run()
        self.in_menu = True

    def load_save_data(self):
        if not SAVE_PATH.exists() or SAVE_PATH.stat().st_size == 0:
            return
        try:
            data = json.loads(SAVE_PATH.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            return

        self.difficulty = int(max(0, min(2, data.get("difficulty", self.difficulty))))
        self.chaos = int(max(0, min(2, data.get("chaos", self.chaos))))
        self.rtx_on = bool(data.get("rtx_on", self.rtx_on))
        self.sound_on = bool(data.get("sound_on", self.sound_on))
        self.volume = float(max(0.0, min(1.0, data.get("volume", self.volume))))
        self.two_player = bool(data.get("two_player", self.two_player))
        self.achievements = {key for key in data.get("achievements", []) if key in ACHIEVEMENTS}
        self.money = int(max(0, data.get("money", self.money)))
        self.owned_upgrades = {key for key in data.get("owned_upgrades", []) if key in SHOP_BY_KEY}
        self.equipped_upgrades = [
            key
            for key in data.get("equipped_upgrades", [])
            if key in self.owned_upgrades and key in SHOP_BY_KEY
        ][:2]
        self.visited_nodes = {
            int(index)
            for index in data.get("visited_nodes", [])
            if isinstance(index, int) and 0 <= index < len(MAP_NODES)
        }

    def save_data(self):
        data = {
            "difficulty": self.difficulty,
            "chaos": self.chaos,
            "rtx_on": self.rtx_on,
            "sound_on": self.sound_on,
            "volume": round(self.volume, 2),
            "two_player": self.two_player,
            "achievements": sorted(self.achievements),
            "money": self.money,
            "owned_upgrades": sorted(self.owned_upgrades),
            "equipped_upgrades": list(self.equipped_upgrades),
            "visited_nodes": sorted(self.visited_nodes),
        }
        try:
            SAVE_PATH.write_text(json.dumps(data, indent=2), encoding="utf-8")
        except OSError:
            pass

    def init_audio(self):
        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init()
            self.sounds = {
                "bounce": make_tone(420, 55, 0.25),
                "break": make_tone(780, 75, 0.28),
                "power": make_tone(980, 120, 0.25),
                "angry": make_tone(145, 180, 0.35),
                "achievement": make_tone(1240, 150, 0.28),
                "choice": make_tone(620, 110, 0.25),
                "enemy": make_tone(240, 90, 0.30),
            }
            self.audio_ready = True
        except pygame.error:
            self.sound_on = False
            self.audio_ready = False

    def play_sound(self, name):
        if not self.sound_on or not self.audio_ready:
            return
        sound = self.sounds.get(name)
        if sound is None:
            return
        sound.set_volume(self.volume)
        sound.play()

    def rules(self):
        return DIFFICULTY_RULES[self.difficulty]

    def has_relic(self, relic):
        return relic in self.relics

    def has_upgrade(self, key):
        return key in self.equipped_upgrades

    def target_paddle_width(self):
        width = PADDLE_W
        if self.has_upgrade("jumbo_handle"):
            width += 42
        return width

    def equipped_label(self):
        if not self.equipped_upgrades:
            return "none"
        return " + ".join(SHOP_BY_KEY[key]["name"] for key in self.equipped_upgrades if key in SHOP_BY_KEY)

    def has_computer(self):
        return "cursed_computer" in self.owned_upgrades

    def current_menu_options(self):
        options = list(MENU_OPTIONS)
        if self.has_computer():
            options.insert(2, "WEBSITE")
        return options

    def add_money(self, amount, reason=""):
        if amount <= 0:
            return
        if self.has_upgrade("golden_coupon"):
            amount = int(math.ceil(amount * 1.5))
        self.money += amount
        self.unlock("first_coin")
        if reason:
            self.ticker = f"+{amount} COINS: {reason}"
            self.ticker_timer = 160
        self.save_data()

    def score_multiplier(self):
        bonus = 1.0
        if self.has_relic("score_charm"):
            bonus += 0.35
        if self.has_upgrade("hot_sauce_ball"):
            bonus += 0.2
        return bonus

    def gain_xp(self, amount):
        self.xp += amount
        while self.xp >= self.next_xp:
            self.xp -= self.next_xp
            self.player_level += 1
            self.next_xp += 12
            self.lives += 1
            self.paddle.width = min(210, self.paddle.width + 10)
            self.set_message(f"RPG LEVEL UP: {self.player_level}", 150)
            self.set_dialogue("RALSEI: The paddle has grown emotionally and statistically.", 220)
            if self.player_level >= 3:
                self.unlock("rpg_level_3")

    def reset_run(self):
        rules = self.rules()
        self.score = 0
        self.lives = rules["lives"]
        self.level = 1
        self.combo = 0
        self.best_combo = 0
        self.blocks_broken = 0
        self.angry_collected = 0
        self.player_level = 1
        self.xp = 0
        self.next_xp = 22
        self.relics = []
        self.in_story_choice = False
        self.story_choices = []
        self.story_title = ""
        self.story_body = ""
        self.enemy_name = "Narrative Brickpile"
        self.enemy_hp = 48
        self.enemy_max_hp = 48
        self.enemy_line = "It has no lore yet, which makes it dangerous."
        self.controls_reversed = False
        self.reverse_timer = 0
        target_width = self.target_paddle_width()
        self.paddle = pygame.Rect(WIDTH // 2 - target_width // 2, PADDLE_Y, target_width, PADDLE_H)
        self.paddle2 = pygame.Rect(WIDTH // 2 - PADDLE_W // 2, PADDLE_Y - 34, PADDLE_W, 12)
        self.paddle_scale_timer = 0
        self.ball = pygame.Rect(WIDTH // 2 - BALL_SIZE // 2, PADDLE_Y - 44, BALL_SIZE, BALL_SIZE)
        self.ball_dx = 3.2 * rules["speed"] * random.choice([-1, 1])
        self.ball_dy = -4.0 * rules["speed"]
        if self.has_upgrade("hot_sauce_ball"):
            self.ball_dx *= 1.12
            self.ball_dy *= 1.12
        self.guard_ready = self.has_upgrade("safety_feather")
        self.sidekick = pygame.Rect(WIDTH // 2 - 28, PADDLE_Y - 92, 56, 10)
        self.sidekick_timer = 0
        self.effects = {
            "ball_hidden": 0,
            "spamton": 0,
            "fountain": 0,
            "world": 0,
            "battle_box": 0,
            "prophecy": 0,
            "kromer": 0,
            "nubert": 0,
            "angry": 0,
            "menu_glitch": 0,
        }
        self.particles.clear()
        self.invaders.clear()
        self.hazards.clear()
        self.falling.clear()
        self.kicker_enemies.clear()
        self.icy_blocks.clear()
        self.game_over = False
        self.victory = False
        self.paused = False
        if self.two_player:
            self.unlock("two_player")
        self.build_level()
        if self.difficulty == 2:
            self.unlock("rude_start")
        if self.chaos == 2:
            self.unlock("chaos_3")
        if not self.in_menu:
            self.spawn_kicker_enemy()

    def build_level(self):
        self.blocks.clear()
        total_width = BLOCK_COLS * BLOCK_W + (BLOCK_COLS - 1) * BLOCK_GAP
        start_x = WIDTH // 2 - total_width // 2
        for row in range(BLOCK_ROWS):
            for col in range(BLOCK_COLS):
                hp = 1
                if self.level >= 2 and row < 2:
                    hp = 2
                if self.level >= 3 and row == 0:
                    hp = 3
                hp += self.rules()["extra_hp"]
                x = start_x + col * (BLOCK_W + BLOCK_GAP)
                y = BLOCK_TOP + row * (BLOCK_H + BLOCK_GAP)
                self.blocks.append(Block(pygame.Rect(x, y, BLOCK_W, BLOCK_H), BLOCK_COLORS[(row + col) % len(BLOCK_COLORS)], hp, hp))

    def unlock(self, key):
        if key in self.achievements or key not in ACHIEVEMENTS:
            return
        self.achievements.add(key)
        self.achievement_text = f"ACHIEVEMENT: {ACHIEVEMENTS[key]}"
        self.achievement_timer = 220
        self.ticker = self.achievement_text
        self.ticker_timer = 220
        self.play_sound("achievement")
        self.save_data()

    def set_message(self, text, frames=130):
        self.message = text
        self.message_timer = frames

    def set_dialogue(self, text, frames=220):
        self.dialogue = text
        self.dialogue_timer = frames

    def add_invader(self, text, x, y, dx, dy, color, size=18, life=220):
        self.invaders.append(InvaderText(text, x, y, dx, dy, life, color, size))

    def is_pikmin_invader(self, obj):
        text = obj.text.lower()
        return any(word in text for word in ("pikmin", "leaf", "flower", "sprout", "help"))

    def invader_rect(self, obj):
        width = max(18, int(len(obj.text) * obj.size * 0.55))
        height = max(18, obj.size + 8)
        return pygame.Rect(int(obj.x - width / 2), int(obj.y - height / 2), width, height)

    def defeat_kicker_enemy(self, enemy, reason):
        if enemy not in self.kicker_enemies:
            return
        self.kicker_enemies.remove(enemy)
        self.score += int(180 * self.score_multiplier())
        self.add_money(4, reason)
        self.gain_xp(5)
        self.spawn_particles(enemy.rect.centerx, enemy.rect.centery, COLORS["white"], 22)
        self.set_message("KICKY ROUND THING GOT SWARMED" if "PIKMIN" in reason else "KICKY ROUND THING BONKED", 120)
        self.play_sound("enemy")

    def spawn_particles(self, x, y, color, count=12):
        for _ in range(count):
            angle = random.random() * math.tau
            speed = random.uniform(1.2, 4.6)
            self.particles.append(Particle(x, y, math.cos(angle) * speed, math.sin(angle) * speed, random.randint(18, 42), color))

    def spawn_power(self, center):
        chance = 0.14 + self.chaos * 0.1
        if self.has_relic("power_magnet"):
            chance += 0.12
        if random.random() > chance:
            return
        angry = random.random() < (0.1 + self.chaos * 0.12)
        if self.has_relic("power_magnet"):
            angry = random.random() < (0.18 + self.chaos * 0.14)
        kind = random.choice(ANGRY_POWER_TYPES if angry else FAKE_POWER_TYPES)
        rect = pygame.Rect(center[0] - 11, center[1] - 11, 22, 22)
        self.falling.append(FallingPower(rect, kind, angry, 2.0 + self.chaos * 0.35))

    def spawn_hazard(self):
        if len(self.hazards) >= 4:
            self.unlock("three_hazards")
            return
        side = random.choice([-1, 1])
        y = random.randint(210, HEIGHT - 170)
        x = -90 if side < 0 else WIDTH + 20
        dx = random.uniform(2.6, 5.3) * -side
        self.hazards.append(Hazard(pygame.Rect(x, y, random.randint(70, 140), 16), dx, random.choice([COLORS["red"], COLORS["purple"], COLORS["yellow"]])))

    def spawn_kicker_enemy(self):
        if len(self.kicker_enemies) >= 1 + (1 if self.chaos == 2 and self.level >= 2 else 0):
            return
        x = random.randint(110, WIDTH - 150)
        y = BLOCK_TOP + BLOCK_ROWS * (BLOCK_H + BLOCK_GAP) + random.randint(10, 44)
        y = min(y, PADDLE_Y - 150)
        stationary = random.random() < 0.28
        dx = 0 if stationary else random.choice([-1.6, 1.6])
        rect = pygame.Rect(x, y, 42, 38)
        self.kicker_enemies.append(KickerEnemy(rect, dx, random.randint(70, 150), 0, stationary))
        self.unlock("outmaway_sighting")
        self.set_dialogue("A round goggle creature has arrived to kick frozen rectangles.", 210)

    def kick_icy_block(self, enemy):
        direction = -1 if enemy.dx < 0 else 1
        if enemy.stationary:
            direction = -1 if self.ball.centerx < enemy.rect.centerx else 1
        rect = pygame.Rect(enemy.rect.centerx + direction * 26, enemy.rect.centery - 11, 26, 22)
        self.icy_blocks.append(IcyBlock(rect, direction * (4.6 + self.chaos * 0.9), 260, 0.0))
        enemy.panic_timer = 26
        enemy.kick_timer = random.randint(95, 165)
        self.unlock("ice_kicked")
        self.play_sound("power")

    def start_map_encounter(self):
        node = MAP_NODES[self.map_selection]
        self.visited_nodes.add(self.map_selection)
        self.save_data()
        self.in_map = False
        self.in_menu = False
        self.reset_run()
        self.enemy_name = node["enemy"]
        self.enemy_hp = node["hp"]
        self.enemy_max_hp = node["hp"]
        self.enemy_line = node["line"]
        self.unlock("map_fight")
        self.set_message(f"ENCOUNTER: {self.enemy_name}", 170)
        self.set_dialogue(self.enemy_line, 260)

    def damage_enemy(self, amount):
        if self.enemy_hp <= 0:
            return
        self.enemy_hp = max(0, self.enemy_hp - amount)
        self.play_sound("enemy")
        if self.enemy_hp <= 0:
            self.unlock("enemy_defeat")
            self.score += int(500 * self.score_multiplier())
            self.add_money(12 + self.level * 3, "ENCOUNTER REWARD")
            self.gain_xp(12)
            self.set_message(f"{self.enemy_name} DEFEATED", 180)
            self.set_dialogue("The map encounter has become less encounterable.", 260)

    def start_minigame(self, name):
        self.active_minigame = name
        if name == "STONKS MARKET":
            self.stonk_cash = 100
            self.stonk_shares = 0
            self.stonk_price = 20
            self.stonk_history = [20]
            self.stonk_timer = 0
            self.stonk_round = 0
            self.menu_story = "BUY LOW. SELL HIGH. PANIC SOMEWHERE IN BETWEEN."
        elif name == "REACTION BAR":
            self.reaction_pos = random.random()
            self.reaction_dir = random.choice([-1, 1])
            self.reaction_result = ""
            self.menu_story = "STOP THE CURSOR INSIDE THE GREEN ZONE."
        elif name == "MEME SLOTS":
            self.slot_reels = ["BALL", "BRICK", "KROMER"]
            self.slot_final_reels = ["BALL", "BRICK", "KROMER"]
            self.slot_spinning = 0
            self.slot_result = ""
            self.menu_story = "PRESS SPACE TO SPIN THE BAD IDEA MACHINE."

    def finish_minigame_reward(self, text, score=0, lives=0, achievement=None):
        if score:
            self.score += score
            self.add_money(max(1, score // 125), "MINIGAME PRIZE")
        if lives:
            self.lives += lives
        if achievement:
            self.unlock(achievement)
        self.set_message(text, 170)
        self.set_dialogue(text, 220)
        self.play_sound("choice")

    def update_stonks(self):
        self.stonk_timer += 1
        if self.stonk_timer < 24:
            return
        self.stonk_timer = 0
        self.stonk_round += 1
        drift = random.choice([-6, -4, -2, 1, 3, 5, 8])
        if self.chaos == 2:
            drift += random.choice([-8, 9])
        self.stonk_price = max(3, min(80, self.stonk_price + drift))
        self.stonk_history.append(self.stonk_price)
        self.stonk_history = self.stonk_history[-24:]
        if self.stonk_round >= 28:
            value = self.stonk_cash + self.stonk_shares * self.stonk_price
            profit = value - 100
            reward = max(0, profit * 8)
            if profit > 0:
                self.finish_minigame_reward(f"STONKS PROFIT: +{reward} SCORE", reward, 0, "stonks_profit")
            else:
                self.finish_minigame_reward("STONKS FAILED UPWARD: +1 LIFE", 0, 1, None)
            self.active_minigame = None

    def stonks_buy(self):
        if self.stonk_cash >= self.stonk_price:
            self.stonk_cash -= self.stonk_price
            self.stonk_shares += 1
            self.play_sound("power")

    def stonks_sell(self):
        if self.stonk_shares > 0:
            self.stonk_shares -= 1
            self.stonk_cash += self.stonk_price
            self.play_sound("power")

    def stop_reaction_bar(self):
        distance = abs(self.reaction_pos - 0.5)
        if distance < 0.055:
            self.reaction_result = "PERFECT"
            self.finish_minigame_reward("REACTION PERFECT: +1 LIFE", 0, 1, "reaction_win")
        elif distance < 0.14:
            self.reaction_result = "GOOD"
            self.finish_minigame_reward("REACTION GOOD: +250 SCORE", 250, 0, None)
        else:
            self.reaction_result = "BAD"
            self.finish_minigame_reward("REACTION BAD: THE BAR MOCKS YOU", 0, 0, None)
        self.active_minigame = None

    def spin_slots(self):
        icons = ["BALL", "BRICK", "KROMER", "DOG", "RTX", "STONKS"]
        self.slot_final_reels = [random.choice(icons) for _ in range(3)]
        self.slot_reels = [random.choice(icons) for _ in range(3)]
        self.slot_spinning = 25
        if len(set(self.slot_final_reels)) == 1:
            self.slot_result = "JACKPOT"
            self.finish_minigame_reward("MEME JACKPOT: +1 LIFE +777 SCORE", 777, 1, "slot_jackpot")
        elif len(set(self.slot_final_reels)) == 2:
            self.slot_result = "TWO OF A KIND"
            self.finish_minigame_reward("MEME PAIR: +200 SCORE", 200, 0, None)
        else:
            self.slot_result = "NOPE"
            self.finish_minigame_reward("MEME SLOTS: NO REFUNDS", 0, 0, None)

    def activate_power(self, kind):
        self.play_sound("power")
        if kind == "pikmin":
            self.set_message("PIKMIN HAVE ARRIVED")
            self.set_dialogue("RALSEI: They seem... enthusiastic?")
            for _ in range(5):
                self.add_invader(random.choice(["PIKMIN", "leaf", "flower", "help"]), random.randint(90, WIDTH - 90), random.randint(160, 430), random.choice([-2, -1, 1, 2]), random.choice([-1, 1]), COLORS["green"], random.randint(14, 22))
        elif kind == "rouxls":
            self.set_message("ROUXLS KAARD MODE")
            self.set_dialogue("ROUXLS: BEHOLD MY STUPIDEST PUZZLE YET")
            self.add_invader("I AM THE DUKE OF PUZZLES!!!", WIDTH // 2, 190, 2, 0, COLORS["purple"], 24, 280)
        elif kind == "dog":
            self.set_message("DOG")
            self.effects["ball_hidden"] = 180
            self.add_invader("annoying dog", self.ball.centerx, self.ball.centery, 0, 0, COLORS["white"], 22, 180)
        elif kind == "confetti":
            self.set_message("CONFETTI INCIDENT")
            for _ in range(90):
                self.spawn_particles(random.randint(40, WIDTH - 40), random.randint(80, HEIGHT - 120), random.choice(BLOCK_COLORS), 1)
        elif kind == "tiny_mode":
            self.set_message("PADDLE SHRINKS")
            self.paddle.width = max(54, self.paddle.width // 2)
            self.paddle_scale_timer = 300
        elif kind == "giant_ego":
            self.set_message("GIANT EGO MODE")
            self.paddle.width = min(210, self.paddle.width + 64)
            self.paddle_scale_timer = 300
        elif kind == "reverse":
            self.set_message("CONTROLS REVERSED")
            self.controls_reversed = True
            self.reverse_timer = 330
        elif kind == "spamton_popup":
            self.set_message("SPAMTON POPUP")
            self.effects["spamton"] = 260
        elif kind == "fountain":
            self.set_message("DARK FOUNTAIN OPENED")
            self.effects["fountain"] = 280
        elif kind == "world_revolving":
            self.set_message("THE WORLD REVOLVING")
            self.effects["world"] = 280
        elif kind == "nubert":
            self.set_message("NUBERT WAVE")
            self.effects["nubert"] = 260
        elif kind == "battle_box":
            self.set_message("BLUE ATTACK WINDOW")
            self.effects["battle_box"] = 260
        elif kind == "prophecy":
            self.set_message("PROPHECY CUTSCENE")
            self.effects["prophecy"] = 240
            self.ticker = "THE LEGEND NOW HAS PATCH NOTES"
            self.ticker_timer = 240
        elif kind == "kromer_rain":
            self.set_message("KROMER STORM")
            self.effects["kromer"] = 280
        elif kind in ANGRY_POWER_TYPES:
            self.activate_angry(kind)

    def activate_angry(self, kind):
        self.play_sound("angry")
        self.angry_collected += 1
        self.unlock("angry_pickup")
        self.effects["angry"] = 320
        self.ticker = "WARNING: BONUS ITEM HAS BECOME COMBATIVE"
        self.ticker_timer = 320
        if kind == "angry_pikmin":
            self.set_message("ANGERY PIKMIN SWARM")
            self.controls_reversed = True
            self.reverse_timer = 360
            for _ in range(10):
                self.add_invader(random.choice(["ANGERY", "PIKMIN!!!", "leaf rage", ">:("]), random.randint(80, WIDTH - 80), random.randint(150, 430), random.choice([-4, -3, 3, 4]), random.choice([-2, -1, 1, 2]), COLORS["red"], random.randint(16, 24), 280)
            self.spawn_hazard()
        elif kind == "angry_rouxls":
            self.set_message("ANGERY ROUXLS MODE")
            self.effects["battle_box"] = 340
            self.effects["menu_glitch"] = 180
            self.paddle.width = 50
            self.paddle_scale_timer = 300
        elif kind == "angry_dog":
            self.set_message("ANGERY DOG INCIDENT")
            self.effects["ball_hidden"] = 280
            self.add_invader("ANGERY DOG", self.ball.centerx, self.ball.centery, 0, 0, (255, 204, 213), 24, 240)
        elif kind == "angry_kromer":
            self.set_message("ANGERY KROMER STORM")
            self.effects["spamton"] = 330
            self.effects["kromer"] = 340
            self.ball_dx = max(-9, min(9, self.ball_dx * 1.18))
            self.ball_dy = max(-9, min(9, self.ball_dy * 1.18))
            self.spawn_hazard()

    def handle_menu_activate(self):
        options = self.current_menu_options()
        self.menu_selection %= len(options)
        option = options[self.menu_selection]
        if option == "START THE INCIDENT":
            self.in_menu = False
            self.reset_run()
            self.set_message("BEGIN")
            self.set_dialogue("KRIS: Here we go again.")
        elif option == "MAP":
            self.in_menu = False
            self.in_map = True
            self.menu_story = "SELECT A BAD PLACE TO VISIT"
        elif option == "WEBSITE":
            self.in_menu = False
            self.in_minigames = True
            self.active_minigame = None
            self.menu_story = "WELCOME TO BLOCKNET. NOTHING HERE IS SECURE."
        elif option == "SHOP":
            self.in_menu = False
            self.in_shop = True
            self.menu_story = "WELCOME TO THE SHOP. NO REFUNDS, ONLY CHARACTER BUILDS."
        elif option == "DIFFICULTY":
            self.difficulty = (self.difficulty + 1) % 3
            self.menu_story = f"DIFFICULTY SET TO {DIFFICULTY_LABELS[self.difficulty]}"
            if self.difficulty == 2:
                self.unlock("rude_start")
            self.save_data()
        elif option == "CHAOS SETTING":
            self.chaos = (self.chaos + 1) % 3
            self.menu_story = f"CHAOS REVISED TO {CHAOS_LABELS[self.chaos]}"
            if self.chaos == 2:
                self.unlock("chaos_3")
            self.save_data()
        elif option == "SETTINGS":
            self.in_menu = False
            self.in_settings = True
        elif option == "ACHIEVEMENTS":
            self.menu_story = f"ACHIEVEMENTS UNLOCKED: {len(self.achievements)}/{len(ACHIEVEMENTS)}"
        elif option == "READ THE PROPHECY":
            self.menu_story = random.choice([
                "THE HERO SHALL DEFEAT THE BRICKS, BUT NOT THE POPUPS.",
                "THREE LIVES. MANY PROBLEMS. EVEN MORE TEXT.",
                "ONE BALL WILL BE REAL. PROBABLY.",
                "THE MENU KNOWS WHAT YOU DID TO THE CLEAN VERSION.",
            ])
        elif option == "LEAVE GRACEFULLY":
            self.save_data()
            self.running = False

    def adjust_setting(self, direction=1):
        option = SETTINGS_OPTIONS[self.settings_selection]
        if option == "RTX":
            self.rtx_on = not self.rtx_on
            if self.rtx_on:
                self.unlock("rtx_on")
            self.save_data()
        elif option == "SOUND":
            self.sound_on = not self.sound_on
            self.save_data()
        elif option == "VOLUME":
            self.volume = max(0.0, min(1.0, self.volume + 0.1 * direction))
            self.play_sound("choice")
            self.save_data()
        elif option == "TWO PLAYER":
            self.two_player = not self.two_player
            if self.two_player:
                self.unlock("two_player")
            self.save_data()
        elif option == "BACK":
            self.in_settings = False
            self.in_menu = True

    def activate_shop_selection(self):
        if self.shop_selection >= len(SHOP_ITEMS):
            self.in_shop = False
            self.in_menu = True
            return
        item = SHOP_ITEMS[self.shop_selection]
        key = item["key"]
        if key not in self.owned_upgrades:
            if self.money < item["cost"]:
                self.menu_story = f"NOT ENOUGH COINS FOR {item['name'].upper()}"
                self.play_sound("angry")
                return
            self.money -= item["cost"]
            self.owned_upgrades.add(key)
            self.unlock("first_purchase")
            if item.get("type") == "unlock":
                if key == "cursed_computer":
                    self.unlock("computer_owner")
                self.menu_story = f"BOUGHT {item['name'].upper()}. WEBSITE OPTION UNLOCKED."
            else:
                self.menu_story = f"BOUGHT {item['name'].upper()}. NOW EQUIP IT LIKE A BUILD."
            self.play_sound("choice")
        elif item.get("type") == "unlock":
            self.menu_story = f"{item['name'].upper()} IS ALREADY INSTALLED"
            self.play_sound("choice")
        elif key in self.equipped_upgrades:
            self.equipped_upgrades.remove(key)
            self.menu_story = f"UNEQUIPPED {item['name'].upper()}"
            self.play_sound("choice")
        else:
            if len(self.equipped_upgrades) >= 2:
                removed = self.equipped_upgrades.pop(0)
                self.menu_story = f"{SHOP_BY_KEY[removed]['name'].upper()} GOT BENCHED"
            self.equipped_upgrades.append(key)
            if len(self.equipped_upgrades) >= 2:
                self.unlock("two_equipped")
            self.menu_story = f"EQUIPPED {item['name'].upper()}"
            self.play_sound("power")
        self.save_data()

    def handle_shop_event(self, event):
        if event.key in (pygame.K_ESCAPE, pygame.K_m):
            self.in_shop = False
            self.in_menu = True
        elif event.key in (pygame.K_UP, pygame.K_w):
            self.shop_selection = (self.shop_selection - 1) % (len(SHOP_ITEMS) + 1)
        elif event.key in (pygame.K_DOWN, pygame.K_s):
            self.shop_selection = (self.shop_selection + 1) % (len(SHOP_ITEMS) + 1)
        elif event.key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_RIGHT, pygame.K_d):
            self.activate_shop_selection()

    def handle_settings_event(self, event):
        if event.key in (pygame.K_ESCAPE, pygame.K_m):
            self.in_settings = False
            self.in_menu = True
        elif event.key in (pygame.K_UP, pygame.K_w):
            self.settings_selection = (self.settings_selection - 1) % len(SETTINGS_OPTIONS)
        elif event.key in (pygame.K_DOWN, pygame.K_s):
            self.settings_selection = (self.settings_selection + 1) % len(SETTINGS_OPTIONS)
        elif event.key in (pygame.K_LEFT, pygame.K_a):
            self.adjust_setting(-1)
        elif event.key in (pygame.K_RIGHT, pygame.K_d, pygame.K_RETURN, pygame.K_SPACE):
            self.adjust_setting(1)

    def handle_map_event(self, event):
        if event.key in (pygame.K_ESCAPE, pygame.K_m):
            self.in_map = False
            self.in_menu = True
        elif event.key in (pygame.K_LEFT, pygame.K_a, pygame.K_UP, pygame.K_w):
            self.map_selection = (self.map_selection - 1) % len(MAP_NODES)
        elif event.key in (pygame.K_RIGHT, pygame.K_d, pygame.K_DOWN, pygame.K_s):
            self.map_selection = (self.map_selection + 1) % len(MAP_NODES)
        elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
            self.start_map_encounter()

    def handle_minigame_event(self, event):
        if event.key in (pygame.K_ESCAPE, pygame.K_m):
            if self.active_minigame:
                self.active_minigame = None
                self.menu_story = "RETURNED TO THE MINIGAME LOBBY WITH MOST LIMBS"
            else:
                self.in_minigames = False
                self.in_menu = True
            return
        if self.active_minigame is None:
            if event.key in (pygame.K_UP, pygame.K_w):
                self.minigame_selection = (self.minigame_selection - 1) % len(MINIGAME_OPTIONS)
            elif event.key in (pygame.K_DOWN, pygame.K_s):
                self.minigame_selection = (self.minigame_selection + 1) % len(MINIGAME_OPTIONS)
            elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
                option = MINIGAME_OPTIONS[self.minigame_selection]
                if option == "BACK":
                    self.in_minigames = False
                    self.in_menu = True
                else:
                    self.start_minigame(option)
            return
        if self.active_minigame == "STONKS MARKET":
            if event.key in (pygame.K_b, pygame.K_d, pygame.K_RIGHT, pygame.K_RETURN, pygame.K_SPACE):
                self.stonks_buy()
            elif event.key in (pygame.K_s, pygame.K_a, pygame.K_LEFT):
                self.stonks_sell()
            elif event.key == pygame.K_h:
                self.menu_story = "HOLDING. THE MARKET TAKES THIS PERSONALLY."
        elif self.active_minigame == "REACTION BAR":
            if event.key in (pygame.K_RETURN, pygame.K_SPACE):
                self.stop_reaction_bar()
        elif self.active_minigame == "MEME SLOTS":
            if event.key in (pygame.K_RETURN, pygame.K_SPACE) and self.slot_spinning <= 0:
                self.spin_slots()

    def handle_event(self, event):
        if event.type == pygame.QUIT:
            self.save_data()
            self.running = False
        elif event.type == pygame.KEYDOWN:
            if self.in_settings:
                self.handle_settings_event(event)
            elif self.in_map:
                self.handle_map_event(event)
            elif self.in_minigames:
                self.handle_minigame_event(event)
            elif self.in_shop:
                self.handle_shop_event(event)
            elif self.in_menu:
                options = self.current_menu_options()
                if event.key in (pygame.K_UP, pygame.K_w):
                    self.menu_selection = (self.menu_selection - 1) % len(options)
                elif event.key in (pygame.K_DOWN, pygame.K_s):
                    self.menu_selection = (self.menu_selection + 1) % len(options)
                elif event.key in (pygame.K_LEFT, pygame.K_RIGHT, pygame.K_a, pygame.K_d, pygame.K_RETURN, pygame.K_SPACE):
                    self.handle_menu_activate()
            else:
                if self.in_story_choice:
                    if event.key in (pygame.K_1, pygame.K_KP1):
                        self.apply_story_choice(0)
                    elif event.key in (pygame.K_2, pygame.K_KP2):
                        self.apply_story_choice(1)
                    elif event.key in (pygame.K_3, pygame.K_KP3):
                        self.apply_story_choice(2)
                    return
                if event.key == pygame.K_ESCAPE or event.key == pygame.K_m:
                    self.in_menu = True
                    self.in_map = False
                    self.in_settings = False
                    self.in_shop = False
                    self.menu_story = "THE MENU HAS RECLAIMED THE TIMELINE"
                elif event.key == pygame.K_p:
                    self.paused = not self.paused
                elif event.key == pygame.K_r:
                    self.in_menu = True
                    self.reset_run()
                elif event.key == pygame.K_g:
                    self.activate_angry(random.choice(ANGRY_POWER_TYPES))

    def update(self):
        if self.message_timer > 0:
            self.message_timer -= 1
        else:
            self.message = ""
        if self.dialogue_timer > 0:
            self.dialogue_timer -= 1
        if self.achievement_timer > 0:
            self.achievement_timer -= 1
        else:
            self.achievement_text = ""
        if self.ticker_timer > 0:
            self.ticker_timer -= 1
        else:
            self.ticker = ""
        for key in list(self.effects):
            if self.effects[key] > 0:
                self.effects[key] -= 1
        if self.reverse_timer > 0:
            self.reverse_timer -= 1
        elif self.controls_reversed:
            self.controls_reversed = False
            self.set_message("CONTROLS NORMAL AGAIN", 90)
        if self.flavor_timer <= 0:
            self.flavor = random.choice(DELTARUNE_LINES)
            self.flavor_timer = random.randint(130, 260)
        else:
            self.flavor_timer -= 1
        self.update_particles()
        self.update_invaders()
        self.update_falling()
        self.update_hazards()
        self.update_kicker_enemies()
        self.update_icy_blocks()
        if self.in_minigames:
            self.update_minigames()
            return
        if self.in_menu or self.in_settings or self.in_map or self.in_shop or self.in_story_choice or self.paused or self.game_over or self.victory:
            return
        self.update_paddle()
        self.update_ball()

    def update_minigames(self):
        if self.active_minigame == "STONKS MARKET":
            self.update_stonks()
        elif self.active_minigame == "REACTION BAR":
            speed = 0.012 + 0.004 * self.chaos + 0.002 * self.difficulty
            self.reaction_pos += speed * self.reaction_dir
            if self.reaction_pos <= 0:
                self.reaction_pos = 0
                self.reaction_dir = 1
            elif self.reaction_pos >= 1:
                self.reaction_pos = 1
                self.reaction_dir = -1
        elif self.active_minigame == "MEME SLOTS" and self.slot_spinning > 0:
            self.slot_spinning -= 1
            icons = ["BALL", "BRICK", "KROMER", "DOG", "RTX", "STONKS"]
            if self.slot_spinning > 0:
                self.slot_reels = [random.choice(icons) for _ in range(3)]
            else:
                self.slot_reels = list(self.slot_final_reels)

    def update_paddle(self):
        keys = pygame.key.get_pressed()
        direction = 0
        if keys[pygame.K_LEFT] or (not self.two_player and keys[pygame.K_a]):
            direction -= 1
        if keys[pygame.K_RIGHT] or (not self.two_player and keys[pygame.K_d]):
            direction += 1
        if self.controls_reversed:
            direction *= -1
        self.paddle.x += direction * 9
        self.paddle.x = max(14, min(WIDTH - self.paddle.width - 14, self.paddle.x))
        if self.two_player:
            p2_direction = 0
            if keys[pygame.K_a]:
                p2_direction -= 1
            if keys[pygame.K_d]:
                p2_direction += 1
            if self.controls_reversed:
                p2_direction *= -1
            self.paddle2.x += p2_direction * 8
            self.paddle2.x = max(14, min(WIDTH - self.paddle2.width - 14, self.paddle2.x))
        if self.has_upgrade("sidekick_sprite"):
            target_x = int((self.ball.centerx + self.paddle.centerx) / 2)
            self.sidekick.centerx += int((target_x - self.sidekick.centerx) * 0.08)
            self.sidekick.centerx = max(42, min(WIDTH - 42, self.sidekick.centerx))
            self.sidekick.y = PADDLE_Y - 92 + int(math.sin(pygame.time.get_ticks() / 180) * 7)
            if self.sidekick_timer > 0:
                self.sidekick_timer -= 1
        if self.paddle_scale_timer > 0:
            self.paddle_scale_timer -= 1
        elif self.paddle.width != self.target_paddle_width():
            center = self.paddle.centerx
            self.paddle.width = self.target_paddle_width()
            self.paddle.centerx = center

    def update_ball(self):
        if self.effects["world"] > 0:
            self.ball_dx += random.uniform(-0.14, 0.14)
            self.ball_dy += random.uniform(-0.14, 0.14)
            self.ball_dx = max(-9, min(9, self.ball_dx))
            self.ball_dy = max(-9, min(9, self.ball_dy))
        if self.effects["fountain"] > 0:
            self.ball_dy -= 0.025
        self.ball.x += int(self.ball_dx)
        self.ball.y += int(self.ball_dy)
        if self.ball.left <= 0 or self.ball.right >= WIDTH:
            self.ball_dx *= -1
            self.play_sound("bounce")
            self.spawn_particles(self.ball.centerx, self.ball.centery, COLORS["cyan"], 4)
        if self.ball.top <= 0:
            self.ball_dy = abs(self.ball_dy)
            self.play_sound("bounce")
            self.spawn_particles(self.ball.centerx, self.ball.centery, COLORS["purple"], 4)
        if self.ball.top > HEIGHT:
            if self.guard_ready:
                self.guard_ready = False
                self.reset_ball_only()
                self.set_message("SAFETY FEATHER SAVED THE BALL", 150)
                self.set_dialogue("The equipped feather committed one useful act.", 210)
                self.play_sound("choice")
                return
            self.lives -= 1
            self.combo = 0
            if self.lives <= 0:
                self.game_over = True
                self.set_message("GAME OVER - R FOR MENU", 999999)
                self.set_dialogue("SUSIE: WELL. THAT HAPPENED.", 999999)
            else:
                self.reset_ball_only()
        if self.ball.colliderect(self.paddle) and self.ball_dy > 0:
            offset = (self.ball.centerx - self.paddle.centerx) / max(1, self.paddle.width / 2)
            self.ball_dy = -abs(self.ball_dy)
            self.ball_dx += offset * 1.4
            self.ball_dx = max(-9, min(9, self.ball_dx))
            self.play_sound("bounce")
            self.spawn_particles(self.ball.centerx, self.ball.centery, COLORS["white"], 8)
        if self.two_player and self.ball.colliderect(self.paddle2) and self.ball_dy > 0:
            offset = (self.ball.centerx - self.paddle2.centerx) / max(1, self.paddle2.width / 2)
            self.ball_dy = -abs(self.ball_dy)
            self.ball_dx += offset * 1.0
            self.ball_dx = max(-9, min(9, self.ball_dx))
            self.play_sound("bounce")
            self.spawn_particles(self.ball.centerx, self.ball.centery, COLORS["blue"], 8)
        if self.has_upgrade("sidekick_sprite") and self.sidekick.colliderect(self.ball) and self.ball_dy > 0:
            self.ball_dy = -abs(self.ball_dy) * 0.92
            self.ball_dx += random.uniform(-0.55, 0.55)
            self.sidekick_timer = 32
            self.play_sound("power")
            self.spawn_particles(self.ball.centerx, self.ball.centery, COLORS["green"], 10)
        self.check_block_collisions()

    def reset_ball_only(self):
        self.ball.center = (WIDTH // 2, PADDLE_Y - 44)
        speed = self.rules()["speed"]
        if self.has_relic("slow_ball"):
            speed *= 0.88
        self.ball_dx = 3.2 * speed * random.choice([-1, 1])
        self.ball_dy = -4.0 * speed

    def start_story_choice(self):
        beat = STORY_BEATS[(self.level - 2) % len(STORY_BEATS)]
        self.in_story_choice = True
        self.story_title = beat["title"]
        self.story_body = beat["body"]
        choices = random.sample(beat["choices"], k=min(3, len(beat["choices"])))
        self.story_choices = [StoryChoice(label, relic, result) for label, relic, result in choices]
        self.set_message("CHOOSE YOUR OWN PROBLEM", 180)
        self.set_dialogue("The story has interrupted the brick violence.", 260)

    def apply_story_choice(self, index):
        if not self.in_story_choice or index >= len(self.story_choices):
            return
        choice = self.story_choices[index]
        self.in_story_choice = False
        self.unlock("story_choice")
        self.add_relic(choice.relic)
        self.play_sound("choice")
        self.set_message(choice.result, 190)
        self.set_dialogue(f"CHOICE: {choice.label}", 240)
        self.falling.clear()
        self.hazards.clear()
        self.invaders.clear()
        self.build_level()
        self.reset_ball_only()

    def add_relic(self, relic):
        if relic not in RELICS:
            return
        if relic not in self.relics:
            self.relics.append(relic)
            self.unlock("first_relic")
        if relic == "wide_paddle":
            center = self.paddle.centerx
            self.paddle.width = min(220, self.paddle.width + 24)
            self.paddle.centerx = center
        elif relic == "safety_pin":
            self.lives += 1
        elif relic == "slow_ball":
            self.ball_dx *= 0.9
            self.ball_dy *= 0.9

    def check_block_collisions(self):
        for block in self.blocks[:]:
            if self.ball.colliderect(block.rect):
                block.hp -= 1
                self.ball_dy *= -1
                self.play_sound("break")
                if block.hp <= 0:
                    self.blocks.remove(block)
                    self.spawn_particles(block.rect.centerx, block.rect.centery, block.color, 12)
                    self.spawn_power(block.rect.center)
                    self.blocks_broken += 1
                    damage = 3 + self.player_level
                    if self.has_upgrade("hot_sauce_ball"):
                        damage += 2
                    self.damage_enemy(damage)
                    self.score += int(100 * self.rules()["score"] * self.score_multiplier())
                    self.add_money(1 + (1 if self.combo >= 4 else 0), "BLOCK BREAK")
                    self.combo += 1
                    self.gain_xp(4)
                    self.best_combo = max(self.best_combo, self.combo)
                    self.unlock("first_break")
                    if self.combo >= 5:
                        self.unlock("combo_5")
                    if self.score >= 5000:
                        self.unlock("score_5000")
                    if random.random() < 0.12 * self.rules()["hazard"]:
                        self.spawn_hazard()
                else:
                    self.score += int(35 * self.rules()["score"] * self.score_multiplier())
                    self.combo += 1
                    self.gain_xp(1)
                if not self.blocks:
                    self.next_level()
                return

    def next_level(self):
        self.level += 1
        if self.level > 3:
            self.victory = True
            self.unlock("victory")
            self.set_message("YOU WIN - R FOR MENU", 999999)
            self.set_dialogue("QUEEN: A WINNER IS YOU LOL", 999999)
            return
        if self.level == 2:
            self.unlock("level_2")
        if self.level == 3:
            self.unlock("level_3")
        self.start_story_choice()
        self.set_message(f"LEVEL {self.level}", 150)

    def update_particles(self):
        for p in self.particles[:]:
            p.x += p.dx
            p.y += p.dy
            p.dy += 0.04
            p.life -= 1
            if p.life <= 0:
                self.particles.remove(p)

    def update_invaders(self):
        for obj in self.invaders[:]:
            if self.is_pikmin_invader(obj) and self.kicker_enemies:
                target = min(self.kicker_enemies, key=lambda enemy: abs(enemy.rect.centerx - obj.x) + abs(enemy.rect.centery - obj.y))
                obj.dx += max(-0.18, min(0.18, (target.rect.centerx - obj.x) * 0.006))
                obj.dy += max(-0.14, min(0.14, (target.rect.centery - obj.y) * 0.005))
                obj.dx = max(-4.2, min(4.2, obj.dx))
                obj.dy = max(-3.2, min(3.2, obj.dy))
            obj.x += obj.dx
            obj.y += obj.dy
            obj.life -= 1
            if obj.x < 50 or obj.x > WIDTH - 50:
                obj.dx *= -1
            if obj.y < 70 or obj.y > HEIGHT - 100:
                obj.dy *= -1
            if obj.life <= 0:
                self.invaders.remove(obj)

    def update_falling(self):
        for item in self.falling[:]:
            item.rect.y += int(item.speed)
            if item.rect.top > HEIGHT:
                self.falling.remove(item)
            elif item.rect.colliderect(self.paddle):
                self.falling.remove(item)
                self.activate_power(item.kind)

    def update_hazards(self):
        for hazard in self.hazards[:]:
            hazard.rect.x += int(hazard.dx)
            if hazard.rect.colliderect(self.ball):
                self.ball_dx *= -1
                self.ball_dy *= -1
            if hazard.rect.right < -120 or hazard.rect.left > WIDTH + 120:
                self.hazards.remove(hazard)
        chance = (0.001 + 0.001 * self.chaos) * self.rules()["hazard"]
        if not self.in_menu and not self.in_settings and not self.in_map and not self.in_minigames and not self.in_shop and not self.paused and random.random() < chance:
            self.spawn_hazard()

    def update_kicker_enemies(self):
        if self.in_menu or self.in_settings or self.in_map or self.in_minigames or self.in_shop or self.in_story_choice or self.paused or self.game_over or self.victory:
            return
        if not self.kicker_enemies and random.random() < 0.0015 * (self.chaos + 1):
            self.spawn_kicker_enemy()
        for enemy in self.kicker_enemies[:]:
            if enemy.panic_timer > 0:
                enemy.panic_timer -= 1
            if not enemy.stationary:
                enemy.rect.x += int(enemy.dx)
                if enemy.rect.left < 30 or enemy.rect.right > WIDTH - 30:
                    enemy.dx *= -1
                    enemy.rect.x += int(enemy.dx) * 2
            enemy.kick_timer -= 1
            if enemy.kick_timer <= 0:
                self.kick_icy_block(enemy)
            for obj in self.invaders[:]:
                if not self.is_pikmin_invader(obj):
                    continue
                if enemy.rect.colliderect(self.invader_rect(obj)):
                    self.invaders.remove(obj)
                    enemy.hp -= 1
                    enemy.panic_timer = 42
                    enemy.kick_timer = max(enemy.kick_timer, 45)
                    self.spawn_particles(int(obj.x), int(obj.y), COLORS["green"], 14)
                    self.unlock("natural_enemies")
                    self.set_dialogue("The tiny plant squad has chosen violence against the kicker.", 180)
                    if enemy.hp <= 0:
                        self.defeat_kicker_enemy(enemy, "PIKMIN SWARM")
                        break
            if enemy.rect.colliderect(self.ball):
                self.ball_dy *= -1
                self.defeat_kicker_enemy(enemy, "KICKER BONK")

    def update_icy_blocks(self):
        if self.in_menu or self.in_settings or self.in_map or self.in_minigames or self.in_shop or self.in_story_choice or self.paused or self.game_over or self.victory:
            return
        for ice in self.icy_blocks[:]:
            ice.rect.x += int(ice.dx)
            ice.spin += ice.dx * 0.04
            ice.life -= 1
            if ice.life <= 0 or ice.rect.right < -40 or ice.rect.left > WIDTH + 40:
                self.icy_blocks.remove(ice)
                continue
            if ice.rect.colliderect(self.ball):
                self.icy_blocks.remove(ice)
                self.ball_dx = -self.ball_dx + ice.dx * 0.18
                self.ball_dy *= -1
                self.spawn_particles(ice.rect.centerx, ice.rect.centery, COLORS["cyan"], 18)
                self.play_sound("break")
                continue
            pikmin_hit = None
            for obj in self.invaders:
                if self.is_pikmin_invader(obj) and ice.rect.colliderect(self.invader_rect(obj)):
                    pikmin_hit = obj
                    break
            if pikmin_hit is not None:
                self.icy_blocks.remove(ice)
                self.invaders.remove(pikmin_hit)
                self.spawn_particles(ice.rect.centerx, ice.rect.centery, COLORS["green"], 10)
                self.spawn_particles(ice.rect.centerx, ice.rect.centery, COLORS["cyan"], 10)
                self.unlock("natural_enemies")
                self.set_dialogue("Ice block versus tiny plant: nature remains concerning.", 160)
                self.play_sound("break")
                continue
            if ice.rect.colliderect(self.paddle):
                self.icy_blocks.remove(ice)
                self.combo = 0
                self.reverse_timer = max(self.reverse_timer, 85)
                self.controls_reversed = True
                self.spawn_particles(ice.rect.centerx, ice.rect.centery, COLORS["cyan"], 16)
                self.set_message("ICY BLOCK KICKED YOUR CONTROLS", 120)
                self.play_sound("angry")
                continue
            if self.two_player and ice.rect.colliderect(self.paddle2):
                self.icy_blocks.remove(ice)
                self.spawn_particles(ice.rect.centerx, ice.rect.centery, COLORS["blue"], 16)
                self.play_sound("break")

    def draw_text(self, text, font_key, color, center=None, topleft=None, right=None):
        surf = self.fonts[font_key].render(text, True, color)
        rect = surf.get_rect()
        if center is not None:
            rect.center = center
        elif topleft is not None:
            rect.topleft = topleft
        elif right is not None:
            rect.topright = right
        self.screen.blit(surf, rect)
        return rect

    def draw(self):
        self.screen.fill(COLORS["bg"])
        self.draw_background()
        if self.in_menu:
            self.draw_menu()
        elif self.in_settings:
            self.draw_settings()
        elif self.in_map:
            self.draw_map()
        elif self.in_minigames:
            self.draw_minigames()
        elif self.in_shop:
            self.draw_shop()
        else:
            self.draw_gameplay()
            if self.in_story_choice:
                self.draw_story_choice()
        pygame.display.flip()

    def draw_background(self):
        for i in range(0, WIDTH, 48):
            color = (13, 17, 28) if i % 96 == 0 else (10, 13, 22)
            pygame.draw.line(self.screen, color, (i, 0), (i - 180, HEIGHT), 1)

    def draw_menu(self):
        self.draw_text("BLOCK BREAKER: REAL CURSED EDITION", "big", COLORS["cyan"], center=(WIDTH // 2, 82))
        website_status = "Website: ONLINE" if self.has_computer() else "Website: buy computer in shop"
        self.draw_text(f"Coins: {self.money}   Equipped: {self.equipped_label()}   {website_status}", "small", COLORS["yellow"], center=(WIDTH // 2, 118))
        options = self.current_menu_options()
        self.menu_selection %= len(options)
        for index, option in enumerate(options):
            y = 150 + index * 32
            selected = index == self.menu_selection
            label = option
            if option == "DIFFICULTY":
                label = f"{option}: {DIFFICULTY_LABELS[self.difficulty]}"
            elif option == "CHAOS SETTING":
                label = f"{option}: {CHAOS_LABELS[self.chaos]}"
            elif option == "ACHIEVEMENTS":
                label = f"{option}: {len(self.achievements)}/{len(ACHIEVEMENTS)}"
            elif option == "SHOP":
                label = f"{option}: {self.money} COINS"
            elif option == "WEBSITE":
                label = "WEBSITE: BLOCKNET DOT WHY"
            color = COLORS["yellow"] if selected else COLORS["white"]
            self.draw_text((">> " if selected else "   ") + label, "normal", color, center=(WIDTH // 2, y))
        if options[self.menu_selection] == "ACHIEVEMENTS":
            names = [name for key, name in ACHIEVEMENTS.items() if key in self.achievements]
            text = " | ".join(names[:4]) if names else "No achievements yet. Suspiciously clean."
            self.draw_text(text, "tiny", (202, 255, 191), center=(WIDTH // 2, 458))
        self.draw_text(self.menu_story, "small", COLORS["white"], center=(WIDTH // 2, 520))
        self.draw_text("UP/DOWN select   LEFT/RIGHT/ENTER/SPACE adjust or activate   M menu   G angry test", "tiny", COLORS["muted"], center=(WIDTH // 2, 558))
        self.draw_text(random.choice(MENU_MEMES), "small", (255, 175, 204), topleft=(56, 164))
        self.draw_text(random.choice(MENU_MEMES), "small", (189, 224, 254), right=(WIDTH - 56, 164))

    def draw_settings(self):
        self.draw_text("SETTINGS THAT ARE PROBABLY REAL", "big", COLORS["cyan"], center=(WIDTH // 2, 86))
        values = {
            "RTX": "ON" if self.rtx_on else "OFF",
            "SOUND": "ON" if self.sound_on else "OFF",
            "VOLUME": f"{int(self.volume * 100)}%",
            "TWO PLAYER": "ON" if self.two_player else "OFF",
            "BACK": "RETURN",
        }
        for index, option in enumerate(SETTINGS_OPTIONS):
            selected = index == self.settings_selection
            y = 178 + index * 54
            color = COLORS["yellow"] if selected else COLORS["white"]
            self.draw_text((">> " if selected else "   ") + f"{option}: {values[option]}", "normal", color, center=(WIDTH // 2, y))
        self.draw_text("RTX adds glow. Two Player gives Player 1 arrows and Player 2 A/D.", "tiny", COLORS["muted"], center=(WIDTH // 2, 506))
        self.draw_text("UP/DOWN select   LEFT/RIGHT or ENTER change   M back", "tiny", COLORS["muted"], center=(WIDTH // 2, 546))

    def draw_shop_sprite(self, sprite, center, scale=1):
        x, y = center
        if sprite == "PADDLE":
            rect = pygame.Rect(0, 0, 62 * scale, 16 * scale)
            rect.center = center
            pygame.draw.rect(self.screen, COLORS["cyan"], rect.inflate(8 * scale, 6 * scale), border_radius=8)
            pygame.draw.rect(self.screen, COLORS["white"], rect, border_radius=6)
            pygame.draw.circle(self.screen, COLORS["bg"], (x - 16 * scale, y - 1 * scale), 3 * scale)
            pygame.draw.circle(self.screen, COLORS["bg"], (x + 16 * scale, y - 1 * scale), 3 * scale)
        elif sprite == "COIN":
            pygame.draw.circle(self.screen, COLORS["yellow"], center, 22 * scale)
            pygame.draw.circle(self.screen, COLORS["orange"], center, 22 * scale, 4)
            self.draw_text("$", "normal", COLORS["bg"], center=center)
        elif sprite == "WING":
            points = [(x - 28 * scale, y + 12 * scale), (x + 26 * scale, y), (x - 28 * scale, y - 16 * scale), (x - 10 * scale, y)]
            pygame.draw.polygon(self.screen, COLORS["white"], points)
            pygame.draw.polygon(self.screen, COLORS["blue"], points, 3)
        elif sprite == "BUDDY":
            pygame.draw.circle(self.screen, COLORS["green"], (x, y), 22 * scale)
            pygame.draw.circle(self.screen, COLORS["white"], (x - 8 * scale, y - 5 * scale), 5 * scale)
            pygame.draw.circle(self.screen, COLORS["white"], (x + 8 * scale, y - 5 * scale), 5 * scale)
            pygame.draw.rect(self.screen, COLORS["yellow"], pygame.Rect(x - 18 * scale, y + 14 * scale, 36 * scale, 7 * scale), border_radius=4)
        elif sprite == "FIRE":
            flame = [(x, y - 28 * scale), (x + 20 * scale, y + 8 * scale), (x, y + 26 * scale), (x - 20 * scale, y + 8 * scale)]
            pygame.draw.polygon(self.screen, COLORS["red"], flame)
            pygame.draw.polygon(self.screen, COLORS["yellow"], [(x, y - 12 * scale), (x + 9 * scale, y + 9 * scale), (x, y + 17 * scale), (x - 9 * scale, y + 9 * scale)])
        elif sprite == "COMPUTER":
            monitor = pygame.Rect(x - 28 * scale, y - 22 * scale, 56 * scale, 38 * scale)
            pygame.draw.rect(self.screen, (20, 34, 48), monitor, border_radius=5)
            pygame.draw.rect(self.screen, COLORS["cyan"], monitor, 3, border_radius=5)
            pygame.draw.rect(self.screen, (6, 14, 22), monitor.inflate(-9 * scale, -9 * scale), border_radius=3)
            self.draw_text("WWW", "tiny", COLORS["green"], center=(x, y - 4 * scale))
            pygame.draw.rect(self.screen, COLORS["muted"], pygame.Rect(x - 8 * scale, y + 17 * scale, 16 * scale, 12 * scale))
            pygame.draw.rect(self.screen, COLORS["white"], pygame.Rect(x - 24 * scale, y + 28 * scale, 48 * scale, 7 * scale), border_radius=3)

    def draw_shop(self):
        self.draw_text("SHOP: BUILD-A-PADDLE WORKSHOP", "big", COLORS["cyan"], center=(WIDTH // 2, 70))
        self.draw_text(f"Coins {self.money}   Equip slots: {self.equipped_label()}", "small", COLORS["yellow"], center=(WIDTH // 2, 108))
        panel = pygame.Rect(72, 130, WIDTH - 144, 414)
        pygame.draw.rect(self.screen, (16, 22, 33), panel, border_radius=14)
        pygame.draw.rect(self.screen, COLORS["yellow"], panel, 2, border_radius=14)
        for index, item in enumerate(SHOP_ITEMS):
            y = 160 + index * 54
            selected = index == self.shop_selection
            owned = item["key"] in self.owned_upgrades
            equipped = item["key"] in self.equipped_upgrades
            row = pygame.Rect(92, y - 19, WIDTH - 184, 48)
            if selected:
                pygame.draw.rect(self.screen, (42, 38, 20), row, border_radius=10)
                pygame.draw.rect(self.screen, COLORS["yellow"], row, 2, border_radius=10)
            self.draw_shop_sprite(item["sprite"], (126, y + 4), 1)
            if item.get("type") == "unlock" and owned:
                status = "INSTALLED"
            else:
                status = "EQUIPPED" if equipped else ("OWNED" if owned else f"{item['cost']} COINS")
            color = COLORS["green"] if equipped else (COLORS["cyan"] if owned else COLORS["white"])
            self.draw_text(f"{item['name']} - {status}", "normal", color, topleft=(172, y - 14))
            self.draw_text(item["desc"], "tiny", COLORS["muted"], topleft=(172, y + 13))
        back_y = 160 + len(SHOP_ITEMS) * 54
        back_color = COLORS["yellow"] if self.shop_selection == len(SHOP_ITEMS) else COLORS["white"]
        self.draw_text((">> " if self.shop_selection == len(SHOP_ITEMS) else "   ") + "BACK TO MENU", "normal", back_color, center=(WIDTH // 2, back_y))
        self.draw_text(self.menu_story, "small", COLORS["white"], center=(WIDTH // 2, 558))
        self.draw_text("UP/DOWN choose   ENTER buy/equip/install   M back", "tiny", COLORS["muted"], center=(WIDTH // 2, 594))

    def draw_map(self):
        self.draw_text("OVERWORLD MAP OF BAD IDEAS", "big", COLORS["cyan"], center=(WIDTH // 2, 78))
        self.draw_text("Pick a node to start a named encounter. It is technically exploration.", "small", COLORS["yellow"], center=(WIDTH // 2, 114))
        start_x = 120
        gap = 180
        y = 300
        points = []
        for index, node in enumerate(MAP_NODES):
            x = start_x + index * gap
            points.append((x, y + int(math.sin(index) * 42)))
        for a, b in zip(points, points[1:]):
            pygame.draw.line(self.screen, COLORS["muted"], a, b, 3)
        for index, node in enumerate(MAP_NODES):
            x, node_y = points[index]
            selected = index == self.map_selection
            visited = index in self.visited_nodes
            color = COLORS["yellow"] if selected else (COLORS["green"] if visited else COLORS["blue"])
            pygame.draw.circle(self.screen, color, (x, node_y), 24)
            pygame.draw.circle(self.screen, COLORS["white"], (x, node_y), 24, 2)
            self.draw_text(str(index + 1), "small", COLORS["bg"], center=(x, node_y))
            self.draw_text(node["name"], "tiny", COLORS["white"], center=(x, node_y + 46))
        node = MAP_NODES[self.map_selection]
        panel = pygame.Rect(170, 420, WIDTH - 340, 96)
        pygame.draw.rect(self.screen, (18, 24, 35), panel, border_radius=8)
        pygame.draw.rect(self.screen, COLORS["yellow"], panel, 2, border_radius=8)
        self.draw_text(f"{node['enemy']}  HP {node['hp']}", "normal", COLORS["yellow"], center=(WIDTH // 2, 448))
        self.draw_text(node["line"], "tiny", COLORS["muted"], center=(WIDTH // 2, 478))
        self.draw_text("LEFT/RIGHT choose   ENTER start encounter   M back", "tiny", COLORS["muted"], center=(WIDTH // 2, 552))

    def draw_minigames(self):
        if self.active_minigame is None:
            self.draw_minigame_hub()
        elif self.active_minigame == "STONKS MARKET":
            self.draw_stonks()
        elif self.active_minigame == "REACTION BAR":
            self.draw_reaction_bar()
        elif self.active_minigame == "MEME SLOTS":
            self.draw_meme_slots()
        self.draw_overlays()

    def draw_minigame_hub(self):
        self.draw_text("BLOCKNET DOT WHY", "big", COLORS["cyan"], center=(WIDTH // 2, 74))
        self.draw_text("Connected via Questionable Computer. Browser history is judging you.", "small", COLORS["yellow"], center=(WIDTH // 2, 112))
        browser = pygame.Rect(92, 142, WIDTH - 184, 344)
        pygame.draw.rect(self.screen, (10, 16, 24), browser, border_radius=12)
        pygame.draw.rect(self.screen, COLORS["cyan"], browser, 2, border_radius=12)
        pygame.draw.rect(self.screen, (26, 32, 42), pygame.Rect(browser.x, browser.y, browser.width, 38), border_top_left_radius=12, border_top_right_radius=12)
        for index, color in enumerate((COLORS["red"], COLORS["yellow"], COLORS["green"])):
            pygame.draw.circle(self.screen, color, (browser.x + 24 + index * 22, browser.y + 19), 7)
        address = pygame.Rect(browser.x + 110, browser.y + 10, browser.width - 135, 18)
        pygame.draw.rect(self.screen, (5, 9, 14), address, border_radius=8)
        self.draw_text("https://blocknet.why/minigames?safe=no", "tiny", COLORS["muted"], topleft=(address.x + 12, address.y + 2))
        card = pygame.Rect(200, 198, WIDTH - 400, 224)
        pygame.draw.rect(self.screen, (15, 23, 34), card, border_radius=14)
        pygame.draw.rect(self.screen, COLORS["blue"], card, 2, border_radius=14)
        for index, option in enumerate(MINIGAME_OPTIONS):
            y = 238 + index * 44
            selected = index == self.minigame_selection
            color = COLORS["yellow"] if selected else COLORS["white"]
            label = option
            if option == "STONKS MARKET":
                label += "  (buy, sell, regret)"
            elif option == "REACTION BAR":
                label += "  (actual skill, allegedly)"
            elif option == "MEME SLOTS":
                label += "  (random nonsense)"
            self.draw_text((">> " if selected else "   ") + label, "normal", color, center=(WIDTH // 2, y))
        self.draw_text("POPUP: You are the 1,000,000th paddle. Probably.", "tiny", COLORS["pink"], center=(WIDTH // 2, 456))
        self.draw_text(self.menu_story, "small", COLORS["white"], center=(WIDTH // 2, 520))
        self.draw_text("UP/DOWN choose   ENTER click link   M close browser", "tiny", COLORS["muted"], center=(WIDTH // 2, 558))

    def draw_stonks(self):
        self.draw_text("STONKS MARKET: THE ECONOMY HAS COLLISION DETECTION", "big", COLORS["green"], center=(WIDTH // 2, 74))
        value = self.stonk_cash + self.stonk_shares * self.stonk_price
        profit = value - 100
        stats = f"Cash ${self.stonk_cash}   Shares {self.stonk_shares}   Price ${self.stonk_price}   Net ${value}   Profit {profit:+}"
        self.draw_text(stats, "normal", COLORS["white"], center=(WIDTH // 2, 122))
        graph = pygame.Rect(120, 174, WIDTH - 240, 250)
        pygame.draw.rect(self.screen, (10, 18, 28), graph, border_radius=12)
        pygame.draw.rect(self.screen, COLORS["green"], graph, 2, border_radius=12)
        if len(self.stonk_history) > 1:
            low = min(self.stonk_history)
            high = max(self.stonk_history)
            span = max(1, high - low)
            points = []
            for index, price in enumerate(self.stonk_history):
                x = graph.left + 18 + int(index * (graph.width - 36) / max(1, len(self.stonk_history) - 1))
                y = graph.bottom - 20 - int((price - low) * (graph.height - 44) / span)
                points.append((x, y))
            pygame.draw.lines(self.screen, COLORS["yellow"], False, points, 4)
            for point in points[-5:]:
                pygame.draw.circle(self.screen, COLORS["cyan"], point, 5)
        self.draw_text("The market updates by itself. After 28 ticks, it cashes out automatically.", "tiny", COLORS["muted"], center=(WIDTH // 2, 456))
        self.draw_text("B/RIGHT/SPACE buy   S/LEFT sell   H hold dramatically   M lobby", "tiny", COLORS["white"], center=(WIDTH // 2, 500))
        self.draw_text(self.menu_story, "small", COLORS["yellow"], center=(WIDTH // 2, 548))

    def draw_reaction_bar(self):
        self.draw_text("REACTION BAR: PRESS SPACE WHEN THE LINE IS RUDELY CENTERED", "big", COLORS["cyan"], center=(WIDTH // 2, 78))
        bar = pygame.Rect(150, 270, WIDTH - 300, 38)
        target = pygame.Rect(WIDTH // 2 - 44, bar.top - 10, 88, bar.height + 20)
        pygame.draw.rect(self.screen, (18, 24, 35), bar, border_radius=16)
        pygame.draw.rect(self.screen, COLORS["green"], target, border_radius=12)
        pygame.draw.rect(self.screen, COLORS["white"], bar, 2, border_radius=16)
        x = bar.left + int(self.reaction_pos * bar.width)
        pygame.draw.line(self.screen, COLORS["yellow"], (x, bar.top - 30), (x, bar.bottom + 30), 6)
        self.draw_text("Green center = prize. Everywhere else = the game becomes smug.", "small", COLORS["white"], center=(WIDTH // 2, 370))
        self.draw_text("SPACE/ENTER stop   M lobby", "tiny", COLORS["muted"], center=(WIDTH // 2, 512))
        self.draw_text(self.menu_story, "small", COLORS["yellow"], center=(WIDTH // 2, 552))

    def draw_meme_slots(self):
        self.draw_text("MEME SLOTS: THREE SYMBOLS ENTER, DIGNITY LEAVES", "big", COLORS["pink"], center=(WIDTH // 2, 80))
        start_x = WIDTH // 2 - 255
        for index, symbol in enumerate(self.slot_reels):
            box = pygame.Rect(start_x + index * 180, 210, 150, 120)
            pygame.draw.rect(self.screen, (25, 20, 34), box, border_radius=18)
            pygame.draw.rect(self.screen, COLORS["yellow"] if self.slot_spinning > 0 else COLORS["pink"], box, 3, border_radius=18)
            self.draw_text(symbol, "normal", COLORS["white"], center=box.center)
        if self.slot_spinning > 0:
            label = "SPINNING..."
        elif self.slot_result:
            label = self.slot_result
        else:
            label = "PRESS SPACE TO MAKE AN UNWISE FINANCIAL DECISION"
        self.draw_text(label, "normal", COLORS["yellow"], center=(WIDTH // 2, 394))
        self.draw_text("SPACE/ENTER spin   M lobby", "tiny", COLORS["muted"], center=(WIDTH // 2, 512))
        self.draw_text(self.menu_story, "small", COLORS["white"], center=(WIDTH // 2, 552))

    def draw_story_choice(self):
        shade = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        shade.fill((0, 0, 0, 188))
        self.screen.blit(shade, (0, 0))
        panel = pygame.Rect(86, 84, WIDTH - 172, HEIGHT - 152)
        pygame.draw.rect(self.screen, (18, 24, 35), panel, border_radius=8)
        pygame.draw.rect(self.screen, COLORS["yellow"], panel, 2, border_radius=8)
        self.draw_text(self.story_title, "big", COLORS["yellow"], center=(WIDTH // 2, 130))
        self.draw_wrapped(self.story_body, self.fonts["small"], COLORS["white"], pygame.Rect(126, 166, WIDTH - 252, 90), 26)
        y = 282
        for index, choice in enumerate(self.story_choices):
            relic_name, relic_desc = RELICS[choice.relic]
            self.draw_text(f"{index + 1}. {choice.label}", "normal", COLORS["cyan"], topleft=(138, y))
            self.draw_text(f"{relic_name}: {relic_desc}", "tiny", COLORS["muted"], topleft=(164, y + 28))
            y += 78
        self.draw_text("Press 1, 2, or 3. This is the Choose Your Own Bad Idea part.", "tiny", COLORS["yellow"], center=(WIDTH // 2, HEIGHT - 110))

    def draw_wrapped(self, text, font, color, rect, line_height):
        words = text.split()
        line = ""
        y = rect.y
        for word in words:
            test = f"{line} {word}".strip()
            if font.size(test)[0] <= rect.width:
                line = test
            else:
                surf = font.render(line, True, color)
                self.screen.blit(surf, (rect.x, y))
                y += line_height
                line = word
        if line:
            surf = font.render(line, True, color)
            self.screen.blit(surf, (rect.x, y))

    def draw_gameplay(self):
        self.draw_blocks()
        for h in self.hazards:
            pygame.draw.rect(self.screen, h.color, h.rect, border_radius=3)
        self.draw_icy_blocks()
        self.draw_kicker_enemies()
        for item in self.falling:
            color = POWER_COLORS[item.kind]
            if item.angry:
                points = [(item.rect.centerx, item.rect.top), (item.rect.left, item.rect.bottom), (item.rect.right, item.rect.bottom)]
                pygame.draw.polygon(self.screen, color, points)
                pygame.draw.polygon(self.screen, COLORS["white"], points, 2)
            else:
                pygame.draw.ellipse(self.screen, color, item.rect)
                pygame.draw.ellipse(self.screen, COLORS["white"], item.rect, 2)
        paddle_glow = COLORS["orange"] if self.has_upgrade("hot_sauce_ball") else (40, 70, 180)
        pygame.draw.rect(self.screen, paddle_glow, self.paddle.inflate(12, 8), border_radius=8)
        pygame.draw.rect(self.screen, COLORS["white"], self.paddle, border_radius=6)
        pygame.draw.circle(self.screen, COLORS["bg"], (self.paddle.centerx - 22, self.paddle.centery - 1), 3)
        pygame.draw.circle(self.screen, COLORS["bg"], (self.paddle.centerx + 22, self.paddle.centery - 1), 3)
        if self.guard_ready:
            self.draw_shop_sprite("WING", (self.paddle.right + 28, self.paddle.centery), 1)
        if self.has_upgrade("sidekick_sprite"):
            buddy_color = COLORS["yellow"] if self.sidekick_timer > 0 else COLORS["green"]
            pygame.draw.rect(self.screen, buddy_color, self.sidekick.inflate(8, 8), border_radius=8)
            pygame.draw.rect(self.screen, COLORS["white"], self.sidekick, border_radius=5)
            self.draw_text("buddy", "tiny", COLORS["green"], center=(self.sidekick.centerx, self.sidekick.y - 14))
        if self.two_player:
            pygame.draw.rect(self.screen, (30, 102, 142), self.paddle2.inflate(10, 6), border_radius=7)
            pygame.draw.rect(self.screen, COLORS["cyan"], self.paddle2, border_radius=5)
        if self.effects["ball_hidden"] <= 0:
            if self.has_upgrade("hot_sauce_ball"):
                pygame.draw.polygon(self.screen, COLORS["red"], [
                    (self.ball.left - 11, self.ball.centery),
                    (self.ball.left + 2, self.ball.top - 7),
                    (self.ball.left + 2, self.ball.bottom + 7),
                ])
                pygame.draw.ellipse(self.screen, COLORS["orange"], self.ball.inflate(4, 4))
            pygame.draw.ellipse(self.screen, COLORS["white"], self.ball)
            pygame.draw.circle(self.screen, COLORS["bg"], (self.ball.centerx - 2, self.ball.centery - 1), 1)
            pygame.draw.circle(self.screen, COLORS["bg"], (self.ball.centerx + 3, self.ball.centery - 1), 1)
            if self.effects["world"] > 0:
                phase = pygame.time.get_ticks() / 120
                px = self.ball.centerx + math.cos(phase) * 26
                py = self.ball.centery + math.sin(phase) * 26
                pygame.draw.circle(self.screen, COLORS["cyan"], (int(px), int(py)), 5)
        self.draw_particles()
        self.draw_invaders()
        self.draw_overlays()
        if self.rtx_on:
            self.draw_rtx_glow()
        self.draw_hud()

    def draw_rtx_glow(self):
        glow = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        for block in self.blocks:
            pygame.draw.rect(glow, (*block.color, 52), block.rect.inflate(14, 14), border_radius=8)
        pygame.draw.ellipse(glow, (255, 255, 255, 82), self.ball.inflate(26, 26))
        pygame.draw.rect(glow, (0, 187, 249, 70), self.paddle.inflate(24, 18), border_radius=10)
        if self.two_player:
            pygame.draw.rect(glow, (0, 245, 212, 70), self.paddle2.inflate(22, 14), border_radius=10)
        if self.enemy_hp > 0:
            pygame.draw.rect(glow, (255, 77, 109, 60), pygame.Rect(268, 52, 424, 22), border_radius=10)
        self.screen.blit(glow, (0, 0), special_flags=pygame.BLEND_ADD)

    def draw_blocks(self):
        for block in self.blocks:
            color = block.color
            if block.hp < block.max_hp:
                color = tuple(max(80, int(c * 0.55)) for c in color)
            pygame.draw.rect(self.screen, color, block.rect, border_radius=4)
            pygame.draw.rect(self.screen, (255, 255, 255), block.rect, 1, border_radius=4)

    def draw_icy_blocks(self):
        for ice in self.icy_blocks:
            shimmer = int(30 + 20 * math.sin(ice.spin))
            color = (120 + shimmer, 220, 255)
            pygame.draw.rect(self.screen, color, ice.rect, border_radius=5)
            pygame.draw.rect(self.screen, COLORS["white"], ice.rect, 2, border_radius=5)
            pygame.draw.line(self.screen, (70, 170, 230), ice.rect.midleft, ice.rect.midright, 2)
            pygame.draw.line(self.screen, (220, 250, 255), ice.rect.topleft, ice.rect.bottomright, 2)

    def draw_kicker_enemies(self):
        for enemy in self.kicker_enemies:
            rect = enemy.rect
            cx, cy = rect.center
            wobble = int(math.sin(pygame.time.get_ticks() / 90) * (4 if enemy.panic_timer > 0 else 2))
            body = pygame.Rect(rect.x, rect.y + wobble, rect.width, rect.height)
            left_ear = [(body.left + 7, body.top + 7), (body.left + 13, body.top - 8), (body.left + 20, body.top + 8)]
            right_ear = [(body.right - 7, body.top + 7), (body.right - 13, body.top - 8), (body.right - 20, body.top + 8)]
            pygame.draw.polygon(self.screen, COLORS["white"], left_ear)
            pygame.draw.polygon(self.screen, COLORS["white"], right_ear)
            pygame.draw.ellipse(self.screen, COLORS["white"], body)
            pygame.draw.ellipse(self.screen, COLORS["muted"], body, 2)
            goggles = pygame.Rect(body.left + 6, body.top + 11, body.width - 12, 13)
            pygame.draw.rect(self.screen, COLORS["red"], goggles.inflate(6, 5), border_radius=8)
            pygame.draw.rect(self.screen, (36, 50, 70), goggles, border_radius=7)
            pygame.draw.circle(self.screen, COLORS["cyan"], (goggles.left + 10, goggles.centery), 4)
            pygame.draw.circle(self.screen, COLORS["cyan"], (goggles.right - 10, goggles.centery), 4)
            shoe_y = body.bottom - 2
            step = -5 if enemy.dx < 0 else 5
            pygame.draw.ellipse(self.screen, COLORS["red"], pygame.Rect(cx - 23 + step, shoe_y, 18, 9))
            pygame.draw.ellipse(self.screen, COLORS["red"], pygame.Rect(cx + 5 + step, shoe_y, 18, 9))
            for dot in range(enemy.hp):
                pygame.draw.circle(self.screen, COLORS["green"], (body.left + 9 + dot * 10, body.bottom + 14), 3)
            if enemy.panic_timer > 0:
                self.draw_text("KICK!", "tiny", COLORS["yellow"], center=(cx, body.top - 18))

    def draw_particles(self):
        for p in self.particles:
            alpha = max(1, min(255, p.life * 8))
            color = tuple(min(255, c + alpha // 8) for c in p.color)
            pygame.draw.circle(self.screen, color, (int(p.x), int(p.y)), 3)

    def draw_invaders(self):
        for obj in self.invaders:
            font_key = "tiny" if obj.size < 16 else "small"
            self.draw_text(obj.text, font_key, obj.color, center=(int(obj.x), int(obj.y)))

    def draw_overlays(self):
        if self.effects["fountain"] > 0:
            for i in range(10):
                x = 70 + i * 90 + random.randint(-8, 8)
                pygame.draw.line(self.screen, (90, 24, 154), (x, HEIGHT - 130), (x + random.randint(-12, 12), 120), 3)
        if self.effects["spamton"] > 0:
            for _ in range(3):
                self.draw_text(random.choice(["SALE", "BIG SHOT", "[[DEAL]]", "CLICK"]), "small", COLORS["pink"], center=(random.randint(100, WIDTH - 100), random.randint(130, 420)))
        if self.effects["battle_box"] > 0:
            rect = pygame.Rect(96, 132, WIDTH - 192, HEIGHT - 270)
            pygame.draw.rect(self.screen, COLORS["blue"], rect, 4, border_radius=6)
        if self.effects["prophecy"] > 0:
            self.draw_text("THE UNNECESSARY LEGEND", "big", (241, 250, 140), center=(WIDTH // 2 + random.randint(-3, 3), 158))
            self.draw_text("A BALL. A PADDLE. A REGRETTABLE NUMBER OF OVERLAYS.", "small", COLORS["white"], center=(WIDTH // 2, HEIGHT - 150))
        if self.effects["kromer"] > 0:
            for i in range(9):
                y = int((pygame.time.get_ticks() / 3 + i * 57) % HEIGHT)
                self.draw_text(random.choice(["$$$", "KROMER", "DEAL"]), "small", COLORS["yellow"], center=(70 + i * 100, y))
        if self.effects["nubert"] > 0:
            for _ in range(2):
                self.draw_text("NUBERT", "small", (183, 239, 122), center=(random.randint(100, WIDTH - 100), random.randint(160, 420)))
        if self.effects["angry"] > 0:
            self.draw_text("ANGERY POWERUP ACTIVE", "big", COLORS["red"], center=(WIDTH // 2, 148 + random.randint(-4, 4)))
            self.draw_text(random.choice(["NOT A BONUS", "INCORRECT REWARD", "HOSTILE PICKUP"]), "small", (255, 179, 193), topleft=(58, HEIGHT - 160))
        if self.effects["menu_glitch"] > 0 or random.random() < 0.003 * (self.chaos + 1):
            self.draw_text("FIGHT  ACT  ITEM  MERCY", "normal", COLORS["white"], center=(WIDTH // 2, HEIGHT // 2))
        if self.message:
            self.draw_text(self.message, "big", COLORS["yellow"], center=(WIDTH // 2, HEIGHT // 2 - 22))
        if self.ticker:
            offset = int((pygame.time.get_ticks() / 5) % (WIDTH + 650))
            self.draw_text(self.ticker, "tiny", COLORS["white"], topleft=(WIDTH - offset, HEIGHT - 24))
        if self.achievement_text:
            pygame.draw.rect(self.screen, (34, 31, 13), pygame.Rect(20, 48, 430, 34), border_radius=6)
            self.draw_text(self.achievement_text, "tiny", COLORS["yellow"], topleft=(32, 56))

    def draw_hud(self):
        hud = (
            f"Score {self.score}  Lives {self.lives}  Level {self.level}  Combo {self.combo}  "
            f"Best {self.best_combo}  RPG Lv {self.player_level} XP {self.xp}/{self.next_xp}  "
            f"Coins {self.money}  Gear {len(self.equipped_upgrades)}/2  Relics {len(self.relics)}  Difficulty {DIFFICULTY_LABELS[self.difficulty]}  "
            f"Chaos {CHAOS_LABELS[self.chaos]}  Ach {len(self.achievements)}/{len(ACHIEVEMENTS)}"
        )
        self.draw_text(hud, "tiny", COLORS["white"], topleft=(18, 14))
        if self.enemy_hp > 0:
            bar = pygame.Rect(270, 54, 420, 14)
            fill = pygame.Rect(bar.x, bar.y, int(bar.width * self.enemy_hp / max(1, self.enemy_max_hp)), bar.height)
            pygame.draw.rect(self.screen, (48, 18, 28), bar, border_radius=7)
            pygame.draw.rect(self.screen, COLORS["red"], fill, border_radius=7)
            pygame.draw.rect(self.screen, COLORS["white"], bar, 1, border_radius=7)
            self.draw_text(f"{self.enemy_name} {self.enemy_hp}/{self.enemy_max_hp}", "tiny", COLORS["white"], center=(WIDTH // 2, 61))
        if self.two_player:
            self.draw_text("P1 arrows   P2 A/D", "tiny", COLORS["cyan"], right=(WIDTH - 18, 14))
        if self.dialogue_timer > 0 and self.dialogue:
            self.draw_text(self.dialogue, "tiny", COLORS["muted"], center=(WIDTH // 2, HEIGHT - 44))
        self.draw_text(self.flavor, "tiny", COLORS["muted"], center=(WIDTH // 2, 44))
        if self.paused:
            self.draw_text("PAUSED", "huge", COLORS["yellow"], center=(WIDTH // 2, HEIGHT // 2))

    def run(self):
        while self.running:
            for event in pygame.event.get():
                self.handle_event(event)
            self.update()
            self.draw()
            self.clock.tick(FPS)
        self.save_data()
        pygame.quit()

    def smoke(self):
        for event in pygame.event.get():
            self.handle_event(event)
        self.update()
        self.draw()
        pygame.quit()


def main():
    smoke_test = "--smoke-test" in sys.argv
    game = Game(smoke_test=smoke_test)
    if smoke_test:
        game.smoke()
    else:
        game.run()


if __name__ == "__main__":
    main()
