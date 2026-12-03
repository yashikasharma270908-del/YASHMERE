
import pygame
import random
import json
import os
import math
from collections import deque

pygame.init()

# ==========================================================
# YASHMERE — THE LIVING CITY
# ==========================================================

WIDTH, HEIGHT = 1280, 720
PANEL_W = 320
MAP_W = WIDTH - PANEL_W
TILE = 40

COLS = MAP_W // TILE
ROWS = HEIGHT // TILE

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("YASHMERE | THE LIVING CITY")
clock = pygame.time.Clock()
pygame.key.set_repeat(350, 60)

FONT = pygame.font.SysFont("segoeui", 16)
SMALL = pygame.font.SysFont("segoeui", 12)
BIG = pygame.font.SysFont("segoeui", 26, bold=True)
MENU_TITLE = pygame.font.SysFont("segoeui", 68, bold=True)
MENU_SUBTITLE = pygame.font.SysFont("segoeui", 20)
MENU_BUTTON_FONT = pygame.font.SysFont("segoeui", 21, bold=True)

BG = (17, 22, 31)
PANEL = (25, 32, 45)
WHITE = (240, 243, 248)
MUTED = (155, 170, 190)
GRASS = (68, 119, 76)
GRID = (80, 137, 88)
ROAD = (65, 73, 85)
ROAD_LINE = (190, 185, 150)
DIVIDER = (65, 78, 95)

COLORS = {
    "HOME": (104, 151, 210),
    "SHOP": (226, 164, 83),
    "OFFICE": (126, 119, 204),
    "FACTORY": (135, 142, 151),
    "PARK": (76, 165, 112),
    "HOSPITAL": (208, 100, 112),
    "SCHOOL": (220, 194, 103)
}

COSTS = {
    "HOME": 500,
    "SHOP": 800,
    "OFFICE": 1200,
    "FACTORY": 1600,
    "PARK": 400,
    "HOSPITAL": 2500,
    "SCHOOL": 2000
}

TYPES = list(COLORS)
SAVE_FILE = "yashmere_save.json"

# ==========================================================
# GAME STATE
# ==========================================================

money = 12000
happiness = 72
day = 1
hour = 7.0

rain = False
paused = False
build_mode = False

selected_type = "HOME"
selected_building = None

buildings = {}
roads = set()
residents = []
cars = []

message = "WELCOME TO YASHMERE"

routine_timer = 0
economy_timer = 0
car_timer = 0

in_game = False
show_settings = False
running = True

# ==========================================================
# HELPERS
# ==========================================================

def notify(text):
    global message
    message = text


def draw_text(text, x, y, font=SMALL, color=WHITE):
    image = font.render(str(text), True, color)
    screen.blit(image, (x, y))


def center(pos):
    return (
        pos[0] * TILE + TILE // 2,
        pos[1] * TILE + TILE // 2
    )


def add_building(pos, kind):
    buildings[pos] = {
        "type": kind,
        "level": 1,
        "name": f"{kind.title()} {len(buildings) + 1}"
    }


# ==========================================================
# OPENING SCREEN
# ==========================================================

def menu_button_layout():
    cx = WIDTH // 2
    return {
        "PLAY": pygame.Rect(cx - 145, 365, 290, 58),
        "SETTINGS": pygame.Rect(cx - 145, 437, 290, 52),
        "EXIT": pygame.Rect(cx - 145, 503, 290, 52),
        "BACK": pygame.Rect(cx - 145, 590, 290, 48)
    }


def draw_menu_button(rect, label, mouse_pos):
    hovered = rect.collidepoint(mouse_pos)
    color = (65, 120, 100) if hovered else (34, 48, 65)

    pygame.draw.rect(screen, color, rect, border_radius=10)
    pygame.draw.rect(
        screen, (100, 150, 145), rect, 2, border_radius=10
    )

    text = MENU_BUTTON_FONT.render(label, True, WHITE)
    screen.blit(text, text.get_rect(center=rect.center))


def draw_menu():
    screen.fill((10, 17, 29))

    # Gradient background
    for i in range(HEIGHT):
        shade = 10 + int(i / HEIGHT * 17)
        pygame.draw.line(
            screen,
            (shade, shade + 8, shade + 19),
            (0, i),
            (WIDTH, i)
        )

    # City skyline
    random.seed(12)

    for x in range(0, WIDTH, 75):
        building_height = random.randint(100, 250)
        building_rect = pygame.Rect(
            x, HEIGHT - building_height, 65, building_height
        )
        pygame.draw.rect(screen, (19, 34, 48), building_rect)

        for wx in range(x + 12, x + 55, 18):
            for wy in range(
                HEIGHT - building_height + 18, HEIGHT - 15, 27
            ):
                pygame.draw.rect(
                    screen, (75, 105, 119), (wx, wy, 6, 9)
                )

    random.seed()

    # Dark cinematic overlay
    overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    overlay.fill((5, 10, 20, 125))
    screen.blit(overlay, (0, 0))

    title = MENU_TITLE.render("YASHMERE", True, (235, 244, 245))
    screen.blit(title, title.get_rect(center=(WIDTH // 2, 160)))

    subtitle = MENU_SUBTITLE.render(
        "THE LIVING CITY", True, (126, 190, 172)
    )
    screen.blit(
        subtitle, subtitle.get_rect(center=(WIDTH // 2, 215))
    )

    tagline = FONT.render(
        "BUILD YOUR CITY. SHAPE ITS FUTURE.", True, MUTED
    )
    screen.blit(
        tagline, tagline.get_rect(center=(WIDTH // 2, 270))
    )

    buttons = menu_button_layout()
    mouse_pos = pygame.mouse.get_pos()

    if show_settings:
        heading = BIG.render("CITY SETTINGS", True, WHITE)
        screen.blit(
            heading, heading.get_rect(center=(WIDTH // 2, 350))
        )

        controls = [
            "B  - Toggle building mode",
            "SPACE  - Pause / Resume",
            "1-7  - Select building",
            "U  - Upgrade building",
            "X  - Demolish building",
            "W  - Toggle rain",
            "N  - Advance day",
            "S / L  - Save / Load city"
        ]

        for i, line in enumerate(controls):
            text = FONT.render(line, True, MUTED)
            screen.blit(
                text,
                text.get_rect(center=(WIDTH // 2, 390 + i * 25))
            )

        draw_menu_button(buttons["BACK"], "BACK", mouse_pos)

    else:
        draw_menu_button(buttons["PLAY"], "PLAY CITY", mouse_pos)
        draw_menu_button(buttons["SETTINGS"], "SETTINGS", mouse_pos)
        draw_menu_button(buttons["EXIT"], "EXIT", mouse_pos)

    footer = SMALL.render(
        "YASHMERE  |  YOUR CITY, YOUR STORY",
        True,
        (110, 130, 150)
    )
    screen.blit(
        footer, footer.get_rect(center=(WIDTH // 2, 680))
    )


# ==========================================================
# CITY GENERATION
# ==========================================================

def generate_roads():
    roads.clear()

    for x in range(COLS):
        for y in range(ROWS):
            if x % 5 == 0 or y % 5 == 0:
                roads.add((x, y))


def generate_city():
    buildings.clear()

    for x in range(COLS):
        for y in range(ROWS):
            if (x, y) in roads:
                continue

            if random.random() > 0.52:
                continue

            if x < 8:
                kind = random.choices(
                    ["HOME", "PARK", "SCHOOL"], [78, 17, 5]
                )[0]
            elif x < 16:
                kind = random.choices(
                    ["SHOP", "OFFICE", "HOME"], [48, 42, 10]
                )[0]
            else:
                kind = random.choices(
                    ["FACTORY", "SHOP", "PARK"], [65, 25, 10]
                )[0]

            add_building((x, y), kind)

    for kind in ["HOSPITAL", "SCHOOL", "PARK"]:
        available = [
            (x, y)
            for x in range(COLS)
            for y in range(ROWS)
            if (x, y) not in roads and (x, y) not in buildings
        ]

        if available:
            add_building(random.choice(available), kind)


# ==========================================================
# PATHFINDING
# ==========================================================

def nearest_road(pos):
    if not roads:
        return None

    return min(
        roads,
        key=lambda r: abs(r[0] - pos[0]) + abs(r[1] - pos[1])
    )


def find_path(start, end):
    if start is None or end is None:
        return []

    queue = deque([start])
    previous = {start: None}

    while queue:
        current = queue.popleft()

        if current == end:
            break

        x, y = current

        neighbours = [
            (x + 1, y), (x - 1, y),
            (x, y + 1), (x, y - 1)
        ]

        for nxt in neighbours:
            if nxt in roads and nxt not in previous:
                previous[nxt] = current
                queue.append(nxt)

    if end not in previous:
        return []

    path = []
    node = end

    while node is not None:
        path.append(node)
        node = previous[node]

    return path[::-1]


def make_route(start, end):
    a = nearest_road(start)
    b = nearest_road(end)

    if a is None or b is None:
        return []

    road_path = find_path(a, b)

    if not road_path:
        return []

    return (
        [center(start)]
        + [center(p) for p in road_path]
        + [center(end)]
    )


# ==========================================================
# RESIDENTS
# ==========================================================

class Resident:
    def __init__(self, number, home, workplace):
        self.number = number
        self.home = home
        self.workplace = workplace
        self.x, self.y = center(home)
        self.route = []
        self.index = 0
        self.speed = random.randint(35, 48)
        self.state = "HOME"

    def choose(self, state):
        if state == "WORK":
            target = self.workplace
        elif state == "PARK":
            parks = [
                p for p, b in buildings.items()
                if b["type"] == "PARK"
            ]
            target = random.choice(parks) if parks else self.home
        else:
            target = self.home

        self.state = state

        current = (
            max(0, min(COLS - 1, int(self.x // TILE))),
            max(0, min(ROWS - 1, int(self.y // TILE)))
        )

        self.route = make_route(current, target)
        self.index = 1 if len(self.route) > 1 else 0

    def update(self, dt):
        if not self.route or self.index >= len(self.route):
            return

        tx, ty = self.route[self.index]
        dx = tx - self.x
        dy = ty - self.y
        distance = math.hypot(dx, dy)

        if distance < 3:
            self.x = tx
            self.y = ty
            self.index += 1
            return

        movement = min(self.speed * dt, distance)
        self.x += dx / distance * movement
        self.y += dy / distance * movement

    def draw(self):
        color = {
            "HOME": (255, 224, 160),
            "WORK": (110, 210, 255),
            "PARK": (120, 255, 160)
        }.get(self.state, WHITE)

        pygame.draw.circle(
            screen, color, (int(self.x), int(self.y)), 4
        )


def create_residents():
    residents.clear()

    homes = [
        p for p, b in buildings.items()
        if b["type"] == "HOME"
    ]

    jobs = [
        p for p, b in buildings.items()
        if b["type"] in ["SHOP", "OFFICE", "FACTORY"]
    ]

    if not homes:
        return

    for i in range(min(40, len(homes) * 2)):
        home = random.choice(homes)
        workplace = random.choice(jobs) if jobs else home
        residents.append(Resident(i + 1, home, workplace))


def update_routines():
    for resident in residents:
        if 7 <= hour < 17:
            destination = "WORK"
        elif 17 <= hour < 21:
            destination = "PARK"
        else:
            destination = "HOME"

        if resident.state != destination:
            resident.choose(destination)


# ==========================================================
# TRAFFIC
# ==========================================================

class Car:
    def __init__(self):
        self.route = []
        self.index = 0
        self.x = 0
        self.y = 0
        self.speed = random.randint(65, 95)
        self.color = random.choice([
            (220, 90, 90),
            (90, 160, 230),
            (235, 190, 80),
            (225, 225, 225)
        ])
        self.new_route()

    def new_route(self):
        if not roads:
            return

        start = random.choice(list(roads))
        end = random.choice(list(roads))
        path = find_path(start, end)
        self.route = [center(p) for p in path]

        if self.route:
            self.x, self.y = self.route[0]
            self.index = 1

    def update(self, dt):
        if not self.route or self.index >= len(self.route):
            self.new_route()
            return

        tx, ty = self.route[self.index]
        dx = tx - self.x
        dy = ty - self.y
        distance = math.hypot(dx, dy)

        if distance < 3:
            self.index += 1
            return

        movement = min(self.speed * dt, distance)
        self.x += dx / distance * movement
        self.y += dy / distance * movement

    def draw(self):
        pygame.draw.rect(
            screen,
            self.color,
            (int(self.x - 7), int(self.y - 4), 14, 8),
            border_radius=3
        )


# ==========================================================
# ECONOMY
# ==========================================================

def calculate_income():
    global money, happiness

    income = len(residents) * 3
    expenses = len(residents) * 2

    for b in buildings.values():
        kind = b["type"]
        level = b["level"]

        if kind == "SHOP":
            income += 55 * level
        elif kind == "OFFICE":
            income += 75 * level
        elif kind == "FACTORY":
            income += 100 * level
        elif kind == "HOSPITAL":
            expenses += 35 * level
        elif kind == "SCHOOL":
            expenses += 25 * level
        elif kind == "PARK":
            expenses += 10 * level

    money += income - expenses
    happiness += 1 if money >= 0 else -3

    for service in ["HOSPITAL", "SCHOOL", "PARK"]:
        if not any(
            b["type"] == service for b in buildings.values()
        ):
            happiness -= 1

    happiness = max(0, min(100, happiness))


def advance_day():
    global day, hour

    day += 1
    hour = 7
    calculate_income()
    update_routines()
    notify("A new city day has begun!")


# ==========================================================
# BUILDING ACTIONS
# ==========================================================

def place_building(pos):
    global money

    if pos in roads or pos in buildings:
        notify("Location is occupied!")
        return

    cost = COSTS[selected_type]

    if money < cost:
        notify("Insufficient city funds!")
        return

    money -= cost
    add_building(pos, selected_type)

    if selected_type == "HOME":
        create_residents()

    notify(f"{selected_type} constructed!")


def upgrade_building():
    global money

    if selected_building not in buildings:
        notify("Select a building first!")
        return

    b = buildings[selected_building]
    cost = 600 * b["level"]

    if money < cost:
        notify("Insufficient funds!")
        return

    money -= cost
    b["level"] += 1
    notify("Building upgraded!")


def demolish_building():
    global selected_building

    if selected_building not in buildings:
        notify("Select a building first!")
        return

    del buildings[selected_building]
    selected_building = None
    create_residents()
    notify("Building demolished!")


# ==========================================================
# SAVE / LOAD
# ==========================================================

def save_city():
    data = {
        "money": money,
        "happiness": happiness,
        "day": day,
        "hour": hour,
        "buildings": [
            {
                "x": p[0],
                "y": p[1],
                "type": b["type"],
                "level": b["level"],
                "name": b["name"]
            }
            for p, b in buildings.items()
        ]
    }

    try:
        with open(SAVE_FILE, "w") as file:
            json.dump(data, file, indent=4)
        notify("CITY SAVED SUCCESSFULLY!")
    except OSError:
        notify("Could not save city!")


def load_city():
    global money, happiness, day, hour
    global selected_building

    if not os.path.exists(SAVE_FILE):
        notify("No saved city found!")
        return

    try:
        with open(SAVE_FILE, "r") as file:
            data = json.load(file)

        money = data["money"]
        happiness = data["happiness"]
        day = data["day"]
        hour = data["hour"]

        buildings.clear()
        selected_building = None

        for b in data["buildings"]:
            pos = (b["x"], b["y"])

            if not (
                0 <= pos[0] < COLS
                and 0 <= pos[1] < ROWS
                and b["type"] in COLORS
            ):
                continue

            buildings[pos] = {
                "type": b["type"],
                "level": b["level"],
                "name": b["name"]
            }

        create_residents()
        notify("CITY LOADED SUCCESSFULLY!")

    except (OSError, ValueError, KeyError, TypeError):
        notify("Could not load city!")


# ==========================================================
# BUTTON LAYOUT
# ==========================================================

def get_button_layout():
    x = MAP_W + 16
    y = 12

    y += 34
    y += 26
    y += 9
    y += 6 * 21
    y += 5
    y += 9
    y += 25

    layout = {}

    for i, kind in enumerate(TYPES):
        col = i % 2
        row = i // 2
        bx = x + col * 140
        by = y + row * 36

        layout["BUILD_" + kind] = pygame.Rect(
            bx, by, 132, 30
        )

    y += 3 * 36 + 7
    y += 8
    y += 25

    control_rows = [
        ("TOGGLE_BUILD", "UPGRADE"),
        ("DEMOLISH", "PAUSE"),
        ("RAIN", "NEXT_DAY"),
        ("SAVE", "LOAD")
    ]

    for left_id, right_id in control_rows:
        layout[left_id] = pygame.Rect(x, y, 135, 32)
        layout[right_id] = pygame.Rect(x + 145, y, 135, 32)
        y += 38

    return layout


def draw_button(rect, label, active=False, hovered=False):
    if active:
        color = (63, 111, 91)
    elif hovered:
        color = (65, 82, 106)
    else:
        color = (43, 55, 73)

    pygame.draw.rect(screen, color, rect, border_radius=7)
    pygame.draw.rect(
        screen, (79, 94, 115), rect, 1, border_radius=7
    )

    text = SMALL.render(label, True, WHITE)
    screen.blit(text, text.get_rect(center=rect.center))


# ==========================================================
# BUTTON ACTIONS
# ==========================================================

def handle_button(name):
    global selected_type, build_mode, paused, rain

    if name.startswith("BUILD_"):
        selected_type = name.replace("BUILD_", "")
        build_mode = True
        notify(f"Selected {selected_type}")

    elif name == "TOGGLE_BUILD":
        build_mode = not build_mode
        notify(
            "Build mode enabled" if build_mode
            else "Build mode disabled"
        )

    elif name == "UPGRADE":
        upgrade_building()

    elif name == "DEMOLISH":
        demolish_building()

    elif name == "PAUSE":
        paused = not paused
        notify(
            "Simulation paused" if paused
            else "Simulation resumed"
        )

    elif name == "RAIN":
        rain = not rain
        notify("Rain enabled" if rain else "Rain stopped")

    elif name == "NEXT_DAY":
        advance_day()

    elif name == "SAVE":
        save_city()

    elif name == "LOAD":
        load_city()


# ==========================================================
# KEYBOARD HANDLER
# ==========================================================

def handle_key(key):
    global selected_type, build_mode, paused, rain

    if key == pygame.K_ESCAPE:
        return False

    elif key == pygame.K_SPACE:
        paused = not paused
        notify(
            "Simulation paused" if paused
            else "Simulation resumed"
        )

    elif key == pygame.K_b:
        build_mode = not build_mode
        notify("Build mode changed")

    elif key == pygame.K_u:
        upgrade_building()

    elif key == pygame.K_x:
        demolish_building()

    elif key == pygame.K_w:
        rain = not rain
        notify("Weather changed")

    elif key == pygame.K_n:
        advance_day()

    elif key == pygame.K_s:
        save_city()

    elif key == pygame.K_l:
        load_city()

    elif pygame.K_1 <= key <= pygame.K_7:
        selected_type = TYPES[key - pygame.K_1]
        build_mode = True
        notify(f"Selected {selected_type}")

    return True


# ==========================================================
# DRAW WORLD
# ==========================================================

def draw_world():
    screen.set_clip(pygame.Rect(0, 0, MAP_W, HEIGHT))

    for y in range(ROWS):
        for x in range(COLS):
            rect = pygame.Rect(
                x * TILE, y * TILE, TILE, TILE
            )

            if (x, y) in roads:
                pygame.draw.rect(screen, ROAD, rect)

                if x % 5 == 0 and y % 5 == 0:
                    pygame.draw.circle(
                        screen, ROAD_LINE, rect.center, 2
                    )
            else:
                pygame.draw.rect(screen, GRASS, rect)
                pygame.draw.rect(screen, GRID, rect, 1)

    for pos, b in buildings.items():
        x, y = pos

        rect = pygame.Rect(
            x * TILE + 5,
            y * TILE + 5,
            TILE - 10,
            TILE - 10
        )

        pygame.draw.rect(
            screen, COLORS[b["type"]], rect, border_radius=5
        )

        if b["type"] != "PARK":
            for wx in range(2):
                for wy in range(2):
                    pygame.draw.rect(
                        screen,
                        (240, 230, 190),
                        (
                            rect.x + 6 + wx * 12,
                            rect.y + 6 + wy * 12,
                            5, 5
                        )
                    )

        if b["level"] > 1:
            draw_text(
                f"L{b['level']}",
                rect.x + 2,
                rect.bottom - 15
            )

        if pos == selected_building:
            pygame.draw.rect(
                screen, WHITE, rect.inflate(5, 5),
                2, border_radius=6
            )

    for car in cars:
        car.draw()

    for resident in residents:
        resident.draw()

    if rain:
        for _ in range(65):
            rx = random.randint(0, MAP_W - 1)
            ry = random.randint(0, HEIGHT - 1)
            pygame.draw.line(
                screen,
                (155, 190, 220),
                (rx, ry),
                (rx - 3, ry + 9),
                1
            )

    if hour >= 19 or hour < 6:
        overlay = pygame.Surface(
            (MAP_W, HEIGHT), pygame.SRCALPHA
        )
        overlay.fill((10, 15, 45, 95))
        screen.blit(overlay, (0, 0))

    screen.set_clip(None)


# ==========================================================
# DRAW DASHBOARD
# ==========================================================

def draw_panel():
    pygame.draw.rect(
        screen, PANEL, (MAP_W, 0, PANEL_W, HEIGHT)
    )

    x = MAP_W + 16
    right = WIDTH - 16
    y = 12

    layout = get_button_layout()
    mouse_pos = pygame.mouse.get_pos()

    screen.blit(BIG.render("YASHMERE", True, WHITE), (x, y))
    y += 34

    draw_text("THE LIVING CITY", x, y, SMALL, MUTED)
    y += 26

    pygame.draw.line(screen, DIVIDER, (x, y), (right, y))
    y += 9

    time_text = (
        f"{int(hour):02d}:"
        f"{int((hour % 1) * 60):02d}"
    )

    stats = [
        ("TREASURY", f"₹{money:,}"),
        ("POPULATION", len(residents)),
        ("HAPPINESS", f"{int(happiness)}%"),
        ("CITY DAY", day),
        ("TIME", time_text),
        ("WEATHER", "RAINY" if rain else "CLEAR")
    ]

    for label, value in stats:
        draw_text(label, x, y, SMALL, MUTED)
        draw_text(value, x + 145, y, FONT, WHITE)
        y += 21

    y += 5
    pygame.draw.line(screen, DIVIDER, (x, y), (right, y))
    y += 9

    draw_text("CONSTRUCT BUILDINGS", x, y, FONT, WHITE)

    for kind in TYPES:
        rect = layout["BUILD_" + kind]
        draw_button(
            rect,
            f"{kind.title()} ₹{COSTS[kind]}",
            selected_type == kind and build_mode,
            rect.collidepoint(mouse_pos)
        )

    y += 25 + 3 * 36 + 7
    pygame.draw.line(screen, DIVIDER, (x, y), (right, y))
    y += 8

    draw_text("CITY CONTROLS", x, y, FONT, WHITE)

    labels = {
        "TOGGLE_BUILD": "BUILD MODE",
        "UPGRADE": "UPGRADE",
        "DEMOLISH": "DEMOLISH",
        "PAUSE": "RESUME" if paused else "PAUSE",
        "RAIN": "STOP RAIN" if rain else "START RAIN",
        "NEXT_DAY": "NEXT DAY",
        "SAVE": "SAVE CITY",
        "LOAD": "LOAD CITY"
    }

    active_buttons = {
        "TOGGLE_BUILD": build_mode,
        "PAUSE": paused,
        "RAIN": rain
    }

    for name, label in labels.items():
        rect = layout[name]
        draw_button(
            rect,
            label,
            active_buttons.get(name, False),
            rect.collidepoint(mouse_pos)
        )

    y += 25 + 4 * 38 + 3
    pygame.draw.line(screen, DIVIDER, (x, y), (right, y))
    y += 8

    draw_text("SELECTED BUILDING", x, y, FONT, WHITE)
    y += 24

    if selected_building in buildings:
        b = buildings[selected_building]
        draw_text(b["name"], x, y, SMALL, WHITE)
        draw_text(
            f"Type: {b['type']} | Level: {b['level']}",
            x, y + 17, SMALL, MUTED
        )
    else:
        draw_text(
            "Click a building to inspect it.",
            x, y, SMALL, MUTED
        )

    status_rect = pygame.Rect(
        MAP_W + 12, HEIGHT - 42, PANEL_W - 24, 30
    )

    pygame.draw.rect(
        screen, (34, 45, 61), status_rect, border_radius=6
    )

    draw_text(
        message[:38],
        status_rect.x + 10,
        status_rect.y + 8,
        SMALL,
        (150, 230, 175)
    )


# ==========================================================
# START CITY
# ==========================================================

generate_roads()
generate_city()
create_residents()

for _ in range(10):
    cars.append(Car())


# ==========================================================
# MAIN LOOP
# ==========================================================

while running:
    dt = min(clock.tick(60) / 1000, 0.05)

    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False

        elif not in_game:

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_RETURN and not show_settings:
                    in_game = True
                elif event.key == pygame.K_ESCAPE:
                    if show_settings:
                        show_settings = False
                    else:
                        running = False

            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:
                    buttons = menu_button_layout()

                    if show_settings:
                        if buttons["BACK"].collidepoint(event.pos):
                            show_settings = False
                    else:
                        if buttons["PLAY"].collidepoint(event.pos):
                            in_game = True
                        elif buttons["SETTINGS"].collidepoint(event.pos):
                            show_settings = True
                        elif buttons["EXIT"].collidepoint(event.pos):
                            running = False

        else:

            if event.type == pygame.KEYDOWN:
                running = handle_key(event.key)

            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:
                    mx, my = event.pos

                    if mx >= MAP_W:
                        layout = get_button_layout()
                        clicked_button = None

                        for name, rect in layout.items():
                            if rect.collidepoint((mx, my)):
                                clicked_button = name
                                break

                        if clicked_button:
                            handle_button(clicked_button)

                    elif 0 <= mx < MAP_W and 0 <= my < HEIGHT:
                        pos = (mx // TILE, my // TILE)

                        if build_mode:
                            place_building(pos)
                        elif pos in buildings:
                            selected_building = pos
                            notify("Building selected")
                        else:
                            selected_building = None

    # SIMULATION
    if in_game and not paused:

        hour += dt * 0.20

        if hour >= 24:
            hour -= 24
            advance_day()

        routine_timer += dt
        economy_timer += dt
        car_timer += dt

        if routine_timer >= 4:
            routine_timer = 0
            update_routines()

        if economy_timer >= 25:
            economy_timer = 0
            calculate_income()

        if car_timer >= 5:
            car_timer = 0
            if len(cars) < 18:
                cars.append(Car())

        for resident in residents:
            resident.update(dt)

        for car in cars:
            car.update(dt)

    # DRAW
    if in_game:
        screen.fill(BG)
        draw_world()
        draw_panel()
    else:
        draw_menu()

    pygame.display.flip()

pygame.quit()
